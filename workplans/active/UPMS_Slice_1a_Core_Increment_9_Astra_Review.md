# UPMS Slice 1a-core Increment 9 Review (Astra)

**Reviewer:** Astra review role; OpenAI GPT-6-family Codex, through the Codex harness.  
**Date:** 23 November 2026, America/Chicago.  
**Governing protocol:** SSDP 7.2.1, explicitly assigned by workplan candidate 4.  
**Decision:** **NO-PASS for increment 9 within its stated scope.**

This is the **additional, same-family review** of Sol’s implementation. It does not satisfy the outside-author-family requirement. Claude’s integration changes are outside my family, but that does not make this an independent-family review of the assembled implementation. I used no subagents.

The review was read-only. I created, edited, renamed and deleted no files; ran no tests, mutants, database operations or application programs; and performed only source inspection, searches and read-only hash/AST checks. Counterexample trajectories below are source-derived, not executed reproductions.

## 1. Checked identities

All **39 supplied hashes matched**, including a final repeat check. The source `tree_digest`, recomputed using the runner’s algorithm, also matched:

`7130a234e5837e1af5dd9ef9f65e291b3a97acd807f55cf09c7d075da9bf75ee`

Hash agreement establishes package identity, not the reported test outcomes.

In the following tables, `W/` means `workplans/active/`; other paths are repository-relative.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Slice_1a_Core_Increment_8b_Second_Repairs_Astra_Review.md` | `33ef0f998cdaaa67aa9c5f290c79ed91eace009031c28f114c2023ebfc513fc0` |
| `.dev/runs/s9/brief.md` | `0a73796ec60784e8e948f657d1af679ca80a1279a56e27286f83c6a70164a83d` |
| `.dev/runs/s9/report.md` | `a0012d81ee6b7163958015f8e660c30299b06fcf943aa05197908e4650619318` |
| `src/upms/README.md` | `a8449a036b9ffb64f4a2eb0ea3ac354523e0601b649e510dcb80de8a538009a8` |
| `src/upms/analyzer.py` | `6c30d79041d21167dde8c8c9ccee5bda8dbd3fd4df547d9dc7e5bbeb1e39b134` |
| `src/upms/lexical.py` | `ee8ee79c978af54dfdf4da905daaba7ce0caac7c3286c174b208772bb21427f3` |
| `src/upms/index.py` | `de58bf5059f7654cc8b98b0d28436b127d3e73d7b565ddf6775ebf7447d7027b` |
| `src/upms/index_jobs.py` | `cdba49f6eaec709ee6e85ef4c7c27326452241e9095786cee4e820429dfd96a4` |
| `src/upms/index_reference.py` | `439236d928c1ce754ab70b6d5af631f12b878256ab024838371e551f7f87ce89` |
| `src/upms/worker.py` | `4075fdfaaf3aee86310fb5c419b2a1e091c65b9ae63a0d5698e94f8ef146e2d1` |
| `src/upms/process.py` | `e20a36b97214394b3e4c3a92cf502676b20da7a0490330b992ab1974b3c53a8e` |
| `src/upms/db/migrations/0008_lexical.sql` | `9dc3b5a908490d36898eb2ed04db990493a1e56b72b3ce0c0a70947e471cb399` |
| `src/upms/db/migrate.py` | `df8ea40743e03c9263eeae8f568b3acec0ff32a449b2dccb7f755252fe5d9b77` |
| `src/upms/daemon.py` | `ba6475a57ccfedeab1e5fb1b0594d93b467baa9b63dfe45eaebb664bd85e49ab` |
| `src/upms/client.py` | `ac619a2d70815cc9ce129225277d5da44d950768158e2399d56fd18089de73a0` |
| `src/upms/config.py` | `36bf00979f877f43450266c6192148f7baef2e3d0f432de15ffe348fe94165ff` |
| `src/upms/committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` |
| `src/upms/cli.py` | `78922f7934f2662c29097dee683ac0dcc78486912201d13319e4aa84d87dfc1c` |
| `src/upms/restore.py` | `5a80c51f9ffb90d5057e0f3a13a3da40c954185c15c87f60debc096bf2245b6a` |
| `src/upms/reads.py` | `65dbc0bdbcc506edf1b0ca564b06fd38f106c9a9b671ddec2bc11b14d7c7a51b` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` |
| `src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` |
| `src/upms/lang.py` | `ba9ba4b8e905ae61b9b4b3238e0338ad0fe216cb38a48630578b790319d4a810` |
| `src/upms/capture.py` | `628cf329f2a1f2d49c1293cb24710f5d7b9a2a567c82e37d014358546477627e` |
| `src/upms/authz.py` | `fdef29fb09985573a7052e88c4fe05dc39063d875e7f8c4b24d1b6a0ac4fd997` |
| `tests/test_index.py` | `658c3bb38d98ffefc65dbc3787383d3db152d8644d5b46f8102e33e682543948` |
| `tests/test_skeleton.py` | `879949557a173f746cf5836faaeb69631732534cc7f04ce0477334d9e6978c02` |
| `tests/test_migrate.py` | `16cd09d9d5680405b7f5467053ea0b531b8d2ebc3bc7235787b2235584faa1fc` |
| `tests/review_mutants.py` | `4edaa83653fa17c5d522c008d649a96c88edd25cf52fdca0de01d95eea7c4e11` |
| `tests/README.md` | `6e94ef4525032a4166a582febd1b6cd0f623b338048ed24bde570d635ed97e2a` |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |

I additionally checked these authority and historical-record hashes:

| File under `W/` | SHA-256 |
| --- | --- |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Gate0_Specification_0_8_Independent_Review.md` | `ddc860429814e68ecf3139ad2a01ace6dd8ae9a9ee7986e5e946c06c8e74ff9f` |
| `UPMS_Gate0_Specification_0_9_Independent_Review.md` | `bc5cd53b267c94a1111b6989785d23110257731085faf709b91e38fe6f5e6824` |
| `UPMS_Gate0_Specification_1_0_Independent_Review.md` | `40db182ec3e9f2102068be5f4fc4eee579b407c93e456826e305f1d074bc8737` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22_Change_History.md` | `5335d1b51f6cfaa6753f217032cdf9d393324d7cce5bd5313958a06619a3aef6` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11_Change_History.md` | `9bd6a08d124607cef6df874988677a0cab759d5752cb21e0c3192ff05eb46501` |

## 2. SERIOUS CHALLENGEs

### SC-I9-01 — Conflicting delta definitions

**Disposition of Sol’s first challenge: sustained, routed to D3/D4 authority reconciliation.**

**Locations:** D4 0.51 §9.3, second bullet; annex 6.28 R6 item 3; implementation `src/upms/index.py:366–368`; scheduling in `src/upms/index_jobs.py`, `schedule`.

**Counterexample:** With published watermarks 100 and 200, a span at position 150 belongs to D4’s delta but not the annex’s delta. This changes the scanned population, delta counts, compaction trigger and work attributed to delta evaluation.

The implementation follows D4 and scans the larger population. Deduplication prevents duplicate returned matches. I found no correctness loss caused by that conservative choice; it nevertheless does not reconcile the two accepted definitions.

**Bounded disposition:** Specify one authoritative delta definition, including whether overlapping exact rescans are permitted additional work and how they are counted. Reconcile scheduling and evidence with that decision. Do not silently change `min` to `max`, or promote I-89 into authority.

This challenge alone is not evidence that the implementation misses matches.

### SC-I9-02 — The unconditional publication bound lacks an admissible failure/workload envelope

**Disposition of Sol’s second challenge: sustained; blocking the present conformance claim. Earliest affected owner: D3 R15, with dependent D4 §9.3.**

**Locations:** Annex R15’s delta-buffer row; D4 §9.3; evidence Appendix B C-9.3-3; `index_jobs.py`, `schedule`; `worker.py`, `main`; reading I-91.

Two concrete trajectories defeat the literal requirement:

1. A canonical commit adds 10,001 spans after the published watermark. The asynchronous indexer cannot publish before that commit makes the delta exceed 10,000.
2. With unpublished spans present, KMS unavailability prevents obtaining the key needed for publication for more than 60 seconds. Polling at 0.5 seconds and triggering at 45 seconds cannot establish publication within 60 seconds.

The test `test_T144_cadence_schedules_a_refresh_for_an_aged_low_watermark` establishes a scheduling decision, not either hard bound.

**Bounded disposition:** Prefer an explicit admitted workload and failure envelope, with observable lag/missed-target behavior and honest exact-delta or unevaluated coverage. If the owner retains an unconditional bound, capture admission and publication must enforce it. I-91 correctly discloses the limitation but cannot amend accepted authority.

D-147 supports stating limits; it does not itself ratify this change to R15.

## 3. Findings

### F-I9-01 — High, blocking: reference-detected false pruning does not trigger containment

**Owner:** D4 implementation/evidence, under D2 §3.4, D4 §9.3 and annex R6 item 8.

**Locations:**

- `tests/test_index.py:159–161`, `ServingCase.same_as_reference`;
- `src/upms/index.py:336–344`, operational false-prune detection;
- `tests/test_index.py:383–405`, overlap-only incident fixture;
- `src/upms/index_jobs.py`, `evaluate` and `stop_pruning`.

**Concrete counterexample:**

1. Publish one segment containing the sole occurrence of `raremark`. Its watermark covers that span, so the delta is empty.
2. Apply the existing incident test’s semantic fault to this segment: replace its summary with a valid encrypted empty dictionary and update its summary reference. This simulates a covering-summary defect, rather than a failed integrity check.
3. Evaluate `Term("raremark")`. The dictionary prunes the segment. No delta match exists in `out.matches`, so the detector at `index.py:338` does not fire. The result permits absence.
4. Run `same_as_reference`. The independent canonical matcher finds the span, and the assertion detects the disagreement.
5. No call records `e1_pruning_incident` or stops pruning. A subsequent evaluation can repeat the false absence.

The defect is **the missing response after detection**, not an expectation that the engine discover every semantically defective dictionary without an oracle. The overlap detector and its persistence path are useful, but cover only one detection route.

This reproduces the implementation form of the historical F-G0-37 concern. Evidence X4 explicitly requires both reference comparison and operational detection to establish containment.

**Bounded repair:** Route a reference-confirmed false-negative prune through the existing `stop_pruning` owner before reporting the comparison failure. Add the single-segment, empty-delta trajectory and verify the incident plus safe subsequent evaluation. Distinguish pruning omissions from other matcher disagreements when classifying the incident.

### F-I9-02 — Medium, blocking for the literal holding claim: lease checks bound use, not retention

**Owner:** D4 key lifecycle, §§3.2, 9.6 and 15.

**Locations:** `src/upms/worker.py:62–81`; `src/upms/lexical.py:140–157`; reading I-87; `tests/test_index.py`, `Storage.test_ML1_keyed_storage_and_citation`.

**Concrete counterexample:**

1. `_stage` obtains an index lease and a unit lease.
2. `store.get` blocks for more than 60 seconds at `lexical.py:154`, or analysis blocks after decryption at `worker.py:68`.
3. Both lease objects remain strongly referenced in the worker. In the latter case, decrypted text also remains referenced.
4. The next `use()` check rejects expiry only after execution resumes. Nothing drops those references at the deadline.

The supplied expiry test hands evaluation an already-expired lease and checks refusal. It does not establish the worker’s maximum holding duration.

**Consequence:** The code supports rejection of expired use at its checks. It does not establish “held for at most 60 s.” This finding does **not** demonstrate a stale segment being published: publication has separate checks, and post-analysis expiry checks reject work.

**Bounded repair:** Either provide a bounded, cancellable lifetime for key-bearing work with deadline cleanup, or obtain an explicit authority clarification limiting the guarantee to permitted use and documenting retention during stalled operations. Another post-operation `use()` check alone does not establish the holding claim. No allocator-zeroization claim is requested.

### F-I9-03 — Low, nonblocking: several mutant descriptions exceed what their edits discriminate

**Owner:** Development evidence.

**Locations:** `tests/review_mutants.py:1078–1080,1099–1117`.

Concrete distinctions:

| Mutant | What its edit actually establishes if killed |
| --- | --- |
| `c9_no_manifest` | Removes the uncertain processing record; the `input_manifest` insertion remains. It does not test omission of the manifest itself. |
| `c9_late_compaction` | Removes the scheduling trigger. It does not establish the publication deadline. |
| `c9_loses_snapshot` | Subtracts one from the reported snapshot position. It does not remove repeatable-read isolation or refresh the catalog mid-query. |
| `c9_reuse_other_version` | Removes the explicit version branch. In the fixture, changed descriptor metadata also changes authenticated associated data, so decryption can fail and safely fall back. The expected reason distinguishes the branch without demonstrating an unsafe old-version prune. |

**Bounded repair:** Narrow these labels and retain their useful checks. Add targeted mutations only where the stronger claim is required: manifest omission, snapshot refresh/isolation loss, and a validly authenticated incompatible-version segment. Report the reason an intended test failed, not merely its name.

## 4. Contract assessment and readings

The reconstructed contract requires version-bound analysis of original bytes, covering summaries, canonical confirmation, complete or explicitly incomplete execution, atomic publication, restricted worker access, protected serving storage, and rebuildability. D2’s pruning guarantee is conditional on summary coverage; detecting a broken premise requires the specified containment response.

| Reading | Disposition |
| --- | --- |
| **I-82 revised** | **Repair supported by inspection.** `reads.py:186,235–237` uses the stand-in identity for requested and selected budget counts and records `budget.tokenizer`; the caller supplies `delivery.sizer.identity`. No pinned-tokenizer qualification follows. |
| **I-83** | **Supported within inspected fixtures.** Grapheme-based mappings preserve original byte intervals through normalization, folding and expansion. Canonical confirmation adds the span’s payload offset. This is not exhaustive Unicode conformance evidence. |
| **I-84** | **Supported by source inspection.** English forms/stems share positions; Chinese words and bigrams have explicit advances; fallback emits trigrams and supported-script words. |
| **I-85** | **Supported as a bounded internal predicate reading.** Complete-path coverage prevents the demonstrated mixed-script shortening. Atoms without a complete path are explicitly refused. The same compiler is shared with the oracle, limiting what differential agreement establishes. |
| **I-86** | **Supported by inspection.** Terms are scope-keyed; all three bodies are encrypted; associated data binds segment identity and metadata; readiness verifies the supplied key. Missing/wrong keys are not deliberately converted into empty results. Physical WAL/temp-file inspection was not performed. |
| **I-87** | **Partly supported.** Attempt-bound key admission, monotonic deadlines and no shared-cache insertion are present. Maximum holding duration is not established: F-I9-02. No assembled worker barrier-invalidation qualification is inferred. |
| **I-88** | **Supported by inspection.** Descriptor, readiness, retirements and completion share one committer transaction. Staging precedes publication. Scope locking and prior-set validation provide complementary serialization checks. |
| **I-89** | **Supported with SC-I9-01.** The transaction pins catalog, bodies and canonical population; overlapping spans are deduplicated. Optional population restriction is an internal seam, not completed retrieval authorization. |
| **I-90** | **Partly supported.** Positive pruning, conservative negation, canonical checking and damaged-metadata fallback are present. Operational overlap detection persists an incident and disables later pruning. Reference-detected containment is missing: F-I9-01. |
| **I-91** | **Merge/rebuild supported; cadence not conforming as an unconditional guarantee.** Both rebuild the complete surviving canonical prefix; later inserts remain delta work. SC-I9-02 remains open. |
| **I-92** | **Supported by inspection.** Missing readiness prevents lexical absence after restore, while targeted E0 reads remain available. Contained-scope compilation uses `und`; deterministic E1 rebuilding is consistent with §14.6. |
| **I-93** | **Adequate as an execution-comparison oracle, with limits.** It separately implements document analysis and positional matching without calling the production analyzer. Shared predicate compilation, libraries and canonical population selection remain common-mode surfaces. |

I found no additional concrete violation in Boolean pruning, within-span phrase matching, ordinary metadata-failure handling, atomic replacement, or the inspected worker column grants.

### Oracle limits

Sharing the compiled predicate is compatible with testing execution of that predicate. It cannot establish that compilation faithfully represents the original request: a shared compiler error can make production and reference agree.

The fixed expected-result fixtures provide some independent discrimination, including the mixed-script shortening case. The reference implementation also closely follows production’s decomposition and uses the same Unicode, stemmer and dictionary dependencies. Accordingly, agreement is useful execution evidence, not independent validation of every analyzer or compiler decision.

### Regression assessment

The inspected additions preserve separate indexer authentication and operation allowlists. The worker connection selects `upms_worker`; migrations retain canonical writes under the core role. The cache-bypass option preserves the existing cached default. CLI rebuild reporting distinguishes pending from published, and restore readiness does not replace E0.

Claude’s four reported integration edits are consistent with the assembled source. This review did not independently establish their authorship history or reproduce their runtime effects.

## 5. Tests, mutants and evidence applicability

The concurrency test is **genuinely concurrent**: three executor threads overlap insertion, staged merge and staged rebuild; a competing rebuild encounters the scope lock; snapshots are evaluated while publication is paused and again after replacement. Its event coordination makes the important interleavings deliberate. It is not unrestricted concurrency stress.

Its default 12 plans and reported 200-plan run are development evidence. They do not close T145’s full evidence workload, deletion/purge branches, or qualification.

All **34 `c9_` definitions** were inspected, and every replacement anchor occurs exactly once in its target file. I did not execute or materialize any mutant. F-I9-03 limits several claimed discriminators; F-I9-01 identifies an uncovered detection path.

At the final check, `tests/review_mutants_result_increment_9.md` did not exist. Therefore:

- The reported 429-test, 93-test and 200-trial outcomes remain **author/integrator reports**, not independently reproduced results.
- Matching `tree_digest` binds the current source to the reported identity but does not authenticate execution logs.
- The `c9_` and repeated `c8b_` mutant outcomes remain unavailable.
- An eventual intended-test kill must be inspected for its actual failure cause.
- Even all intended kills would not resolve the counterexamples in this record.

The pinned `o200k_base` result remains unqualified. Rendering, similarity, retrieval authorization, tag correction, purge and assembled case closure remain with their stated later increments.

## 6. Decision and closure conditions

**NO-PASS for increment 9 within its stated scope.**

The decision rests on concrete trajectories:

- **F-I9-01:** an explicitly detected false-negative prune leaves subsequent pruning enabled;
- **SC-I9-02:** permitted burst/outage trajectories defeat the unconditional publication requirement;
- **F-I9-02:** stalled key-bearing work exceeds the stated holding bound despite later use rejection.

Re-review needs a bounded repair of the reference-detection response, an authoritative cadence disposition, and resolution of the key-holding claim. SC-I9-01 requires reconciliation of the two delta definitions. F-I9-03 is nonblocking evidence correction.

The outside-family review and intended-mutant outcomes remain separate requirements. This record accepts no implementation, closes no evidence case, and grants no deployment or gate authority.

## 7. Findings, null envelope, variants and tension search

**Material findings:** SC-I9-01, SC-I9-02 and F-I9-01 through F-I9-03 above. No empirical scientific discovery or new contradiction in D1’s exact-fact distinction or D2’s covering-summary proposition was established.

**Realized results and null envelope:** I reviewed reported development outcomes and prepared review evidence. I produced hash and structural-anchor observations, but no application results. The examined envelope was the pinned original-text E1 implementation, its authority chain, worker/publication/rebuild paths, affected interfaces, test definitions and mutant definitions. Materially unexamined areas include live PostgreSQL/socket execution, physical plaintext scans, actual key retention during stalls, performance at F-ENV, the pending mutants, pinned-tokenizer behavior, and later-increment integration. Materiality was judged against exact retrieval, honest absence, key handling and the workplan’s increment-9 exit criterion.

**Variants:** One assembled implementation candidate was assessed. I reviewed 34 deliberate `c9_` fault variants without running them. No implementation or parameter variant was selected through my own experiments, and I reused no held-out data. Sol reports four development repair trajectories, six mutant spot checks and 108 offline predicates; the request reports integration fixes and further runs. I did not reconstruct or deduplicate that earlier search history, so no total trial count is claimed.

**Recorded-tension search:** I searched local authority, ratifications, change histories, review/closure records and `history/SEMANTIC_EVOLUTION.md`, using D1 1.22/its predecessor, D2 1.11/predecessor identifiers, F-44, F-46, summary failure, pruning, watermarks, cadence and token sizing. Relevant entries include:

| Record and native asserter | Recorded status and consequence here |
| --- | --- |
| **F-G0-33**, Codex’s specification 0.8 review | Raises missing summary-failure stimuli against D2 §3.4. Specification 0.9 records repair through SUMM-1. Current damaged-metadata branches retain that obligation. |
| **F-G0-37**, Codex’s specification 0.9 review | Raises missing containment after detection. Specification 1.0 records documentary repair through X4. That is not runtime closure; F-I9-01 identifies the remaining implementation trajectory. |
| **SC618-02 / SC619-01**, historical Codex reviews and Astra’s core-6.25 closure ledger | The records progress from omitted pruning cost, through partial repair and a remaining budget comparison issue, to the ledger’s recorded closure under D2 §§2, 7.1–7.3. No performance conclusion is inferred here. |
| **F-I8BS-01**, Astra’s increment-8b second-repairs review | Records a nonblocking stand-in unit mismatch against D2 §2 and D1 F-46. The present source repairs that specific labeling defect. |
| **D2 1.11 change history**, Claude | Records the SC-D2110-01 unit repairs. This supports preserving the reference/stand-in distinction, not treating stand-in sizes as calibrated reference sizes. |
| **D1 1.22 change history**, Claude | Records identity-neutrality repairs and retained predecessor tensions concerning attribution, sealed identity and proxy channels. This review does not disposition those broader tensions or qualify later ranking/embedding behavior. |
| **Sol’s increment-9 report** | Raises the two unresolved delta/cadence challenges. Both are explicitly dispositioned above, without treating the report as authority. |

Remote issue trackers and private review channels were not accessed; their contents remain outside this search. Historical dispositions are reported as their records state them, not independently promoted into current runtime closure.

Prior memory supplied only review-boundary guidance; current authority and candidate identities were checked directly. This message is the sole review artifact produced. Filing it in the project’s review home remains outstanding under the read-only instruction.

