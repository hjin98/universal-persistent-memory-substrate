# UPMS Increment 16c-8c, 16c-8d, Closure Ledger and Merge Fixes Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family. “Astra” is the requested review designation; the exact backend variant is not exposed in this session.  
**Harness:** Codex API agent, read-only filesystem and shell inspection.  
**Date:** 6 December 2026.  
**Governing protocol:** SSDP 7.2.1.

No files were created, edited, renamed or deleted. No tests, mutants or application workloads were run. No agents were launched. This review is outside Claude’s model family; shared specifications, fixtures and prior review assumptions remain possible common-mode limitations. Technical review does not constitute owner acceptance.

## SERIOUS CHALLENGE disposition

**SC-16C8C-01: the observed availability problem is credible, but the alleged specification contradiction is not established.**

D4 0.77 §10.5, line 467, says `processing.unprocessed` **names spans** not indexed or embedded. Section 10.4 also says an answer names unembedded spans beside an absence statement. Replacing these identities with a count is not clearly authorized.

However, §10.10 explicitly specifies `recovery_unavailable{reason: page_over_limits}` when no class can hold the smallest page, including when required coverage causes the overflow. Thus, listing the pending spans and refusing an oversized page is an expressly permitted outcome. Section 9.2’s indexing bound does not itself promise an answerable page for every delta below 10,000 spans.

The expected-failure test at `cd98ec2:tests/test_increment16c8c_db.py:1042` checks pending-span **count**, but not the 60-second age condition or a normally operating indexing service. It therefore does not establish failure under every relevant workload precondition.

**Disposition:** retain an owner-facing D4 adequacy question: whether routine indexing lag should be allowed to make all default classes unanswerable. Do not classify the current failure as a demonstrated contradiction, silently substitute counts, or treat the expected failure as contract evidence. A stronger challenge needs a bound-workload trajectory with count, age, worker progress and page-size measurements.

No additional upstream Serious Challenge was established.

## Findings

### F-A16C8-01 — Medium — Hub reuse remains incomplete for a small, nonempty retrieval result

**Location:** `cd98ec2:src/upms/overview.py:869–878`; `tests/test_increment16c8c_db.py:406`.

After `grow_retrieval`, reuse is allowed when:

```python
hub_size <= hub_quota or hit_start >= len(hits)
```

The second condition tests whether retrieval was empty **before packing**, not whether the available hits have now been exhausted.

**Counterexample:** a mandatory checkpoint exceeds the hub’s quarter; one small retrieval hit fits; further hub lines would fit in the remaining space. Here `hub_size > hub_quota`, `hit_start < len(hits)`, and `hit_end == len(hits)`. Neither condition permits hub growth. The page leaves usable space while reporting omitted hub lines.

The new tests cover many hits, no hits, and a small hub. They omit this oversized-checkpoint/few-hits combination.

**Bounded repair:** determine reuse from the retrieval work remaining after packing, preserving the existing rule that borrowed hub lines yield before retrieval hits. Add both-layer cases with an oversized checkpoint and a small nonempty hit set. No upstream contract change is needed.

### F-A16C8-02 — High — TE-02 remains violated in `get_context` retrieval text

**Location:** `2d3ed7c:src/upms/overview.py:963–975`; `src/upms/search.py`, `context_hits`, especially its projected `modality` and `act_state`; `tests/test_increment16c8d_db.py`, `StatusSurvives`.

The `_line_text` fix correctly preserves coordination kind/status in hub and expansion text. A separate renderer, `_retrieval_text`, still ignores `modality` and `act_state`, except for the separate decision qualification.

**Counterexample:** retrieve a commitment through `get_context`. Its JSON contains `modality: commitment` and `act_state: open` or `fulfilled`; its retrieval text contains “exact match” and the value, without those fields. Closing the commitment can leave that text unchanged. Another hub line elsewhere does not repair the missing qualification on this rendering, especially across pagination.

`StatusSurvives` exercises search, expansion and L0 overview, but never this retrieval renderer.

**Bounded repair:** preserve kind/status in `_retrieval_text`, then test open and fulfilled commitments through real `get_context` calls at both layers and across pagination. Recheck packing because the additional text changes page sizes. Keep TE-02 partial until the affected renderings are covered.

### F-A16C8-03 — High — T97 does not simulate a year of maintenance at the pilot workload

**Location:** `cd98ec2:tests/test_increment16c8c_db.py:883–944`; A report, T97 disposition.

The test runs maintenance using the ordinary clocks, then changes `canonical.record.committed_at` to dates in 2031. It does not advance the clocks that retention or cleanup would consult, nor age the release, processing and tombstone records.

**Counterexample:** a cleanup job deleting release records older than 90 days can remain dormant throughout this test. All releases were created during one short execution; changing unrelated record timestamps afterward does not stimulate the cleanup’s age predicate. The retained-set assertions can therefore pass despite the forbidden behavior.

The “D-128 ratios” claim also overstates the fixture. One deletion and one correction/redaction among 20 new events are not the stated 1% and 0.5% monthly rates. Profile 0.60 §3.7 additionally names a burst of 1,000 deletions in an hour. The test supplies neither that burst nor an accepted scaling rule.

**Bounded repair:** inject time into the actual maintenance and retention owners before their work runs, preserve independently tracked expected identities, and distinguish a small lifecycle witness from the pilot-year case. Bind any scaled workload explicitly; do not mark T97 closed under a merely proposed reading.

### F-A16C8-04 — Medium — The mutant totals include failures that do not prove the claimed discrimination

**Location:** A’s `.dev/wip/c8c/run_mutants8c.py:22–35,53–56`; B’s `.dev/wip/c8d/run_mutants.py`, `run` and kill classification; both mutant logs.

Both private runners classify a nonzero one-test run as a failure without establishing that the intended property assertion was reached. They retain a shortened exception summary rather than the full causal record.

Two concrete examples matter:

- **`c16c8c_release_cleanup`:** the recorded failure is `InsufficientPrivilege`, before any release disappears. This demonstrates a database protection, not that T97’s retention assertion catches cleanup.
- **`c16c8d_ch2_heading_in_chunk_record`:** the mutant puts heading text into the rendering-identity field. The log reports failure of the revision-set assertion, before the field-content assertions at lines 625–628. It corrupts another locator contract instead of isolating a valid stored record containing illicit heading text.

**Bounded repair:** report these as incidental failures, not demonstrated catches of the named assertions. Construct valid bad states at the relevant boundary, retain complete failure attribution, and pair the intended tests with unchanged controls. Preserve the database privilege protection rather than weakening it in production.

### F-A16C8-05 — Medium — Q4-6’s process-residue check omits retained text

**Location:** `2d3ed7c:tests/test_increment16c8d_db.py:236–267,311–336`; B report’s Q4-6 closure.

The process scan receives vector markers only. Text markers are checked against tables, files and stderr, not process caches.

**Counterexample:** retaining an abandoned label as:

```python
committer.last_offered_label = key["label"]
```

would violate the stated request-local text property while leaving these assertions green. `resident_vectors` neither receives that marker nor examines strings for it.

**Bounded repair:** inspect the relevant live owner/cache objects for text as well as vectors, with narrowly identified exclusions for the test’s own references. Add a text-retention mutant. Keep Q4-6’s cache-text branch open.

### F-A16C8-06 — Medium — F-16C8D-02 diagnoses the wrong authorization boundary

**Location:** B report, F-16C8D-02; `2d3ed7c:src/upms/logged.py:450–509`; `src/upms/deletion.py:158–227,576–582,674–706`.

The report infers missing startup authorization from `Operation.authorize`, but startup’s unresolved-entry path calls `handler.apply_live`.

For deletion, that path calls `_fresh` → `snapshot`, which rereads scope permissions and the session grant, checks read/write/curate rights, and includes authorization bindings in the preview digest. Failure or a changed digest raises `preview_changed` before applying the barrier.

**Counterexample to the report:** append a deletion operation without committing it, withdraw the session’s relevant grant, then resolve the entry. The static path reaches current-right checks and refuses the stale preview. It does not blindly apply the deletion.

**Bounded repair:** withdraw the claimed missing-authorization defect in a new report revision. Add the missing startup grant-revocation case, asserting a durable void outcome and no tombstone. Runtime confirmation remains needed; that evidence gap is distinct from the disproved call-path diagnosis.

### F-A16C8-07 — Medium — The ledger incorrectly attributes W-28’s deferral to §4.1

**Location:** `LEDGER.md:14–17`; `audit_D.md`, W-28 row; implementation workplan §4.1.

The ledger says W-27 **and W-28** are deferred to increment 20 “as workplan §4.1 allows.” Section 4.1 names W-27/N-27 only. W-28’s one-node protection claim is a deterministic contract obligation.

**Counterexample:** the application status correctly disclaims node-loss durability, but the evidence record claims it. Audit D explicitly says that evidence-record branch is missing. Calling the whole row “later” removes a current deterministic gap from the closure inventory.

**Bounded repair:** classify W-28 as partial, separating its realized status branch from the missing evidence-record assertion. On that change alone, the totals become **84 partial and 1 later**, with the other categories unchanged. Recompute the full ledger after the remaining reconciliation.

### F-A16C8-08 — Medium — CH-2’s “closed for storage” label exceeds the inspected vector coverage

**Location:** `2d3ed7c:tests/test_increment16c8d_db.py:610–640`; inherited `tests/test_increment16c8b_db.py:2172–2222`; B report, CH-2.

The new test checks independent stored-vector equality only for version 1. For version 2 it checks revision presence and locator contents. The inherited independent version-2 storage test uses the single F-STRUCT `subsection` fixture.

**Counterexample:** incorrect version-2 vectors for another valid F-STRUCT shape can pass the new test, provided the revision and locator metadata remain correct. A disagreement about chunk boundaries does not prevent independently recomputing the vector for the actual stored window, as the new version-1 branch already does.

**Bounded repair:** distinguish storage-format coverage, version-1 vector coverage, and version-2 vector coverage. Recompute version-2 vectors across the applicable fixtures using independently constructed headers and actual window bytes; retain the separate CH-1 layout question.

## Production-change assessment

| Change | Assessment |
|---|---|
| A: hub-share reuse and overflow ordering | Required direction under D4 §10.8. Dropping borrowed hub lines before sacrificing a hit is sound. Reuse remains incomplete: F-A16C8-01. |
| A: `budget.selected_tokens` | Core 6.34 §10.3 requires the field. The implementation uses the already computed page excerpt count, consistent with the current search content accounting. It is included before final serialization and sizing. No production defect established. The new schema test checks presence, not numeric equality; a constant-zero value would evade that particular assertion. |
| B: `_line_text` kind/status | Necessary and locally correct. Checkpoints retain their separate rendering path; decisions retain their existing qualifications. The affected surface is incomplete because `_retrieval_text` is separate: F-A16C8-02. |
| D: weakened `language_tag` schema | Server-side validation remains intact. `lifecycle.py:177–186` requires exactly `span`/`tag`, rejects Boolean/noninteger/out-of-range spans, validates tag well-formedness, and requires an existing span. `bcp47.is_well_formed` explicitly rejects nonstrings. |
| D: `hook=None` fixture member | Correctly supplies the attribute consumed by backup preflight. It changes the stand-in, not production behavior. |

Dropping nested schema properties does remove client-facing type guidance and permits invalid shapes through schema-only validation; the daemon still rejects them. I found no accepted requirement that those particular nested types must be advertised. Actual client interoperability and the claimed **1,992-token** total were not independently executed.

## Case and mutant dispositions

These are static assessments of the new evidence plus the inspected inherited tests, not newly measured passes.

| A row | Disposition |
|---|---|
| T17 / CM-1 | Substantial real delivery/release-owner coverage: MCP result construction, independent recounting, quota admission and shared allowance concurrency. The concurrent matrix covers four reads, not every content-bearing mutation. Full row closure still requires the assembled branch map and execution. |
| X21 | NO-PASS: F-A16C8-01. The packer-only small-hub test is useful local evidence but does not replace caller-level coverage. |
| X24 | Field-presence and payload-loss paths exercise real producers. Numeric `selected_tokens` validation remains weaker than the production claim. |
| X25 | Scheduler ordering and admission guards are exercised. Explicitly entering `processing.capture()` establishes the guard’s behavior, not the complete capture scheduling trajectory. |
| T155 | Useful deterministic purge/debt evidence through real rewrites and decoded live segments. It does not qualify bound-size rewrite performance. |
| T168 | Useful burst, backpressure, barrier and failure-state evidence. Eight deletions do not realize the D-128 burst. The bound workload remains owed. |
| X6 | Tests real admission and accounting, but manually starts the sweep and ordinary lanes and aborts their jobs. It does not demonstrate automatic reservation of worker capacity under sustained competition. |
| T97 | NO-PASS: F-A16C8-03 and F-A16C8-04. |
| T159 | The 240-record prefix and narrowing oracle are useful partial evidence. Full F-ENV remains unexecuted. The expected-failure assertion is not an established normative obligation. |

| B row | Disposition |
|---|---|
| ENC-1 | The entry-point dump checks inspect live kernel state before configuration loading. Cache expiry and key-inventory tests exercise relevant owners. Replica/backup copies and actual worker-cache trajectories remain open; inventory completeness lacks its dedicated mutant. |
| Q3-5 | The query-vector mutant targets a real retained array and the scan can detect it. Coverage is limited to the inspected Python object graph and stored encodings, not arbitrary native allocations. |
| Q4-6 | Partial: F-A16C8-05. |
| ORD-1 | Useful stored/shown-key scan and a directly targeted disclosure mutant. The finite numeric encodings scanned are a stated coverage limit. |
| TE-02 | NO-PASS: F-A16C8-02. |
| X7 | Strong byte-tampering and same-principal/different-session witness through the token owner. The authentication-removal mutant plausibly reaches the refusal assertion. |
| X3 | The inherited test asserts distinct attempts, manifests and outcomes correctly. Its restart is a graceful in-process `Instance` replacement, not a crashed daemon process. Credit that branch only. |
| Q4-5 | The inherited restart test and deferred-detection protection support the reported reading. No separate general redetection operation was established. Process-restart coverage remains distinct. |
| CH-2 | Partial: F-A16C8-08; CH-1 layout remains separately open. |
| HC-1(f) | Useful coverage of every listed agent tool plus greeting, with an owner-status positive control. The greeting mutant directly targets the asserted leak. |
| Q4-1, Q4-2, X31, T04 | Explicitly unfinished. Socket restrictions explain missing execution; they do not discharge the obligations or move them to increment 20. |

**Mutant-by-mutant static screening:** all 26 A and 11 B definitions were read.

- A’s allowance, envelope, requested-bound, layer, quota, four context-packing, selected-field, payload-integrity, queue-ordering, three sweep, rewrite/debt, three purge-failure/backpressure, monthly-growth and discover-count/unexplored mutants have plausible paths to a relevant assertion. Some recorded catches occur at a broader assertion than the mutant’s name suggests. None was independently rerun.
- A’s `release_cleanup` does **not** demonstrate its intended retention assertion.
- B’s dumpability, inventory-key disclosure, expiry, query-vector cache, label-vector cache, ordering disclosure, status rendering, token authentication, uncertain-attempt and host-greeting mutants plausibly discriminate their respective targeted properties.
- B’s heading-in-chunk-record mutant fails through locator/revision integrity before its intended content assertion.
- The two inherited Q4-5 mutant reruns were inspected as supporting evidence, not counted as newly introduced mutants.

“Owed” is a valid disclosure for genuinely bound-hardware, provider or owner-value-dependent work. It is not closure. Ordinary deterministic tests, process fixtures, the 1,000-operation workload construction and missing assertions cannot be deferred merely because they are expensive or unavailable in this sandbox.

## Closure-ledger sample

At `d623bf4`:

- **V-3:** the code really assigns commit time and `exact` precision unconditionally. The stated code observation is correct.
- **S-7:** the watchdog adds its configured grace to the lease deadline. The stated strict-expiry concern is grounded in code, separate from the worker-at-barrier owner question.
- **V-1:** the inherited entitlement test parses actual search groups under removed scope-read permission; its positive branch is substantive.
- **V-6:** the purge tests decode published E1/E2 postings and inspect A removal; this is stronger than a serving-time denial proxy.
- **T97:** the base lacks the new annual workload witness; “none” is consistent with the sampled base.
- **X16/X31(i):** the withdrawal is justified. Exact key identifiers are resolved through the key registry; structural-atom treatment must not be substituted for that route.
- **W-28:** the deferral is incorrect, as F-A16C8-07 records.

I did not validate all 258 verdicts. The sampled results do not justify promoting the ledger’s 166 “realized” rows to independently verified closure. V-13, RETRY-1 and X27 still require their recorded semantic distinctions to be resolved; this review does not dispose of them by analogy.

## Verdicts

| Subject | Verdict | Basis |
|---|---|---|
| **A — 16c-8c** | **NO-PASS** | Incomplete hub reuse; T97’s unsupported closure; remaining workload and mutation-evidence limits. |
| **B — 16c-8d** | **NO-PASS** | A remaining status-rendering defect, overstated residue/vector coverage, and explicitly unfinished contract branches. F-16C8D-02 itself is not substantiated. |
| **C — Closure ledger** | **NO-PASS** | Incorrect W-28 deferral; sampled rather than independently established aggregate closure. Useful as a provisional gap inventory. |
| **D — Merge fixes** | **PASS with recorded limits** | Server validation survives and the fixture repair is appropriate. Token count, client compatibility and merged regression were not independently run. |

## Identity record

All supplied brief/report/ledger hashes matched recomputation. D-208’s D4, evidence, core and D2 hashes also matched. Paths below are relative to `R`; authority filenames are under `workplans/active/`.

```text
A commit  cd98ec2846b57a16598fef9fbc6a15e43655335f
A parent  d623bf424f605244ecbe65a2b372406f1758487a
B commit  2d3ed7cc95691afaac26edbacaf767cbcb70c087
B parent  31531f4978cef6a921b28b95f8b264d8fe37c1a1
D commit  3f517a5b9ccd8bf984b65aeaa2cfec33e27ed5b3

SHA-256  Path
4eb957f493928433d6193bd8ad36a0da7d0b6a611625d77c405756471ca0a5e3  .dev/runs/c16c8c/brief.md
03637dd92a90ed06d65dd4de2534ac1da12ff8a81c5b5f0e7baefe67a53b9098  .dev/wt8c/.dev/wip/c8c/REPORT.md
e3f3bdffc7c5ea511894af80f84fc72e245be7f6d3089c77bd53527fca583a59  .dev/runs/c16c8d/brief.md
09f75e86c93204bcfd8af4260c43909a9d729b0f58e8279d452c43037d26722f  .dev/wt8d/.dev/wip/c8d/REPORT.md
90e54b0d1cac7cd88c40d23086248b4b14737a45ae7562de1b2422bf54d872a2  .dev/wip/i16c/closure/LEDGER.md
a2aa61372ad84081a188c7e9783f472c292ea588dbfd002d708cf09b5bc228ec  .dev/wip/i16c/closure/brief.md
b51d797989a0ff7441cfaafccacf2f04c09abbc0383da0cd6b672b940db2bfea  .dev/wip/i16c/closure/audit_A.md
b149b730cff38ebc811e7ac0e8919aab2f13f324463a8d1fb9cbfc3c73e16b6b  .dev/wip/i16c/closure/audit_B.md
76e779580f440622703aeea60619c996ca5f6d1d35e0f8aa7893a8aa3d2ce5a1  .dev/wip/i16c/closure/audit_C.md
690367b11d757b171ff89d4962782dc26044bccc8996d987e49eb4270171c704  .dev/wip/i16c/closure/audit_D.md

ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0  UPMS_Owner_Ratification_D207_Package_2026-12-03.md
508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md
d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6  UPMS_Architecture_Manual_Review_Candidate_6_34.md
d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d  UPMS_Retrieval_Method_D2_Candidate_1_18.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  UPMS_Pilot_Profile_Binding_Candidate_0_60.md
```

Changed-file bytes were hashed directly from the named Git objects:

```text
9846767ffbca9518cdaf217cc4ee39815e25e692670d1abb1bb14b9019225abf  cd98ec2:src/upms/overview.py
1a06c83ff1a86ed9d3ca31f108b7224978dabfeaf45da5cb9466fd7627ff3e1d  cd98ec2:src/upms/search.py
a47fcb72bdab55646d5282cdfed4a29ad64fceafb5ca592dc9860178038d022e  cd98ec2:tests/fenv8c.py
89b989964f88fa544ea655a335e6864c44c29dcb1bda7faf749961baec1a457f  cd98ec2:tests/review_mutants.py
07ab4671dda3067f339e493d886d6f2b646fe8924e7e6ff733f01382bdb0905c  cd98ec2:tests/test_increment16c8c_db.py

30fc8a079ca3cf4e4514d8973a45b6dd77541c7ad70b29e13bbc0fc0e4961f0d  2d3ed7c:src/upms/overview.py
713d70624007efbf54ebb56777a56588b7f1756acd7d6979e0e6202a8595a433  2d3ed7c:tests/review_mutants.py
a7ae9567c0bdb7181dc19cfc15f173c4c710f9cf0fcea08703277b04bc7f1c50  2d3ed7c:tests/test_increment16c8d.py
4f4163cd2f3bba3a3bf6940813656fa85f8db3103caac509dbdcd7c20dbff82e  2d3ed7c:tests/test_increment16c8d_db.py

9abe090c64ab93f6b5b4036409a39f3e5a21e6636bc9abb5fdc26d9c2b6c6dd9  3f517a5:src/upms/mcp.py
94181040e44c7fcb21a61ebbc8498f5c371b8d84e438012dec23c36b2c3922a2  3f517a5:tests/test_replica.py
```

Selected execution-record and runner identities:

```text
49d7cf5d4b625e34bf9a0c7e0f8172071cd87c6d2bd97c3fb8d54a5f7ba3819d  A run_mutants8c.py
cf723687fe86f9e05d0435f76855f7a8021a2097d6ce3ad19052b254a97677e0  A mutants.log
d959575675fafe006231242b725859a68ca2bd67921cf253588d128352510658  A mutants-r2.log
b5626f69f3f9181a7bb17095d71f6cbaa87eac78ba9a7811b73a54ce70465444  A run3-module-final.log
db8c2ef64db8102bbe3570dc4ab3739562ef476c09dd20b5d8c99a9294b7439f  B run_mutants.py
448442d1620244a2382ea88f23b43423beae8e7d911ebff905aaa601988bc6e0  B final.log
```

Here A/B log names are relative to their respective report directories.

## Execution limits and required disclosures

**What requires a run:** all new test outcomes; intended-assertion mutant catches; the concrete hub-packing and context-rendering trajectories; startup grant-revocation behavior; merged A+B budget effects; exact CM-7 sizing; actual daemon/worker crashes; full F-ENV; bound workload/timing; replica/archive/provider cases; and the complete assembled regression. The inspected successful logs remain builder evidence, not independently reproduced results.

**Material findings:** F-A16C8-01 through F-A16C8-08 above, plus the bounded SC-16C8C-01 disposition. No delegated findings exist.

**Realized results and null envelope:** this work reviewed reported synthetic execution results and prepared implementation-review evidence. It produced no new application results. Examined areas were the named diffs, enforcing call paths, new tests/mutants, selected logs and ledger claims. Materially unexamined areas include complete runtime behavior, all 258 ledger rows, full hardware/provider qualification, native-memory residue, and the final assembled candidate. Materiality was judged by authorization, retained evidence, semantic rendering, resource bounds and closure claims. No retention/projection change was made. This captured record is the deliverable; repository persistence is left to its custodian.

**Variants:** five distinct Git snapshots were inspected: the two candidates, their two bases and the merge-fix commit. Thirty-seven new mutant definitions and two inherited mutant reruns were reviewed; none was executed. Selection followed the requested package and targeted counterexamples. No held-out data were used. A reports seven test-construction iterations and three production edits; B reports one production change and an unspecified number of revised test expectations. Earlier development history is incomplete, so these are not a total search count.

**D1/D2 tensions:** no new D1 scientific judgment was made. The accounting assessment consulted D2 1.18 §§2/7.3. Searches covered 1,391 active Markdown files, the empty archive tree and semantic history, using current/predecessor D2 revision names, method filenames, `selected_tokens`, SC-R10-A/B and F-D207-R3-01. Search matches were locators, not complete reviews.

The inspected records preserve these statuses:

- **SC-R10-A/B:** semantic history, authored as project history, records the accounting/cap revisions and owner ratification D-191/D-192. Current D4 still explicitly states structure-overflow limits.
- **F-D207-R3-01:** the Astra review records low, nonblocking editorial residue in D2 1.18 §10.8; Claude’s D-208 ratification record explicitly carries it forward. This review does not independently close it.

Native issue services were not accessed in this read-only local review; their tension coverage is unknown. No conclusion here asserts a complete absence of recorded tensions.

