# UPMS Increment 16c-8c and 16c-8d Repairs and 16c-8e Review (Astra)

**Reviewer:** Codex, OpenAI GPT-6 family, AI. Astra is the requested review designation; the exact backend variant is not exposed in this session.  
**Harness:** Codex API agent; read-only shell, Git inspection and upstream source retrieval.  
**Date:** 6 December 2026.  
**Governing protocol:** SSDP 7.2.1.

No files were created, changed, renamed or deleted. No tests, mutants or application workloads were run. No agents were launched. This review is outside Claude’s model family. Shared specifications, fixtures and dependency implementations remain common-mode limitations. Sol’s repairs were read to establish E’s final state, not independently accepted here.

## Identity binding

`R` means `/home/samjin/agent-skills/universal-persistent-memory-substrate`.

All seven supplied document hashes matched recomputation:

```text
SHA-256                                                          Path relative to R
a9c7fda232d1c79483a08691fc4d68a4999d0977abc2c63febf296b202591128  .dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Increment_16c8c_8d_Ledger_Astra_Review.md
71e47c11be1f90504fa333109b9a04d75cd3cd106083fb00e2ea6b962a314607  .dev/runs/c16c8c2/brief.md
16e32da7eed16865425839d4b0af9c7c8863a51fb9427bf38ec157e69a44c72e  .dev/wt8c/.dev/wip/c8c/REPORT-r2.md
8739295c446467f720c0590a81672ef1434f81a500784a156de4a1e9c62ce55a  .dev/runs/c16c8d2/brief.md
022c77de0e19c2dfd9745aa34f159d31c71c3b7f1ce7309ab542671e445e4084  .dev/wt8d/.dev/wip/c8d/REPORT-r2.md
39df17bef3185578e6c151ea83372628bd776050aefcef77b939885a10da8040  .dev/runs/c16c8e/brief.md
12f725c9cf5a0a3e7e90ceb0efe1c3cc70710866a16f8f03c9982251c6932ae3  .dev/wt8e/.dev/wip/c8e/REPORT.md
```

Git identities:

```text
A2 baseline cd98ec2846b57a16598fef9fbc6a15e43655335f
A2 candidate 5d0efb8c0b7b778ea0786a4449d44f442e02421d
B2 baseline 2d3ed7cc95691afaac26edbacaf767cbcb70c087
B2 candidate 62d3026e5f3f391adf74f472dd72a3c92384f74e
B parent     31531f4978cef6a921b28b95f8b264d8fe37c1a1
E baseline   9393eafff64977ab458971fe5738900b7e7c56ab
E authored   25cb1225e76c495d497df03f4596ed0a996d1acb
E reviewed   96bffcdc6d6f86ba3f0c3565f4f5e3affa215ff5
8a           e97d2a39d20ae03b6c6d97d3348134648069561e
```

A2 and B2 worktrees were clean at their named candidates. `wt8f` had advanced to `ed5268e42bae6425ebff56476c15ec477e0dbe66`; E was therefore read from the requested Git objects.

Changed-file hashes, computed from those objects:

```text
219001d7c6fe6937e5583f209967b9037c6f2ebe732b86de6948df2c2d898755  5d0efb8:src/upms/overview.py
463ac11b24671f753c6cd2147d722fe451bfd4f84bf331e6f31256f9dc82a003  5d0efb8:tests/review_mutants.py
8d9fffef25bc337468d2089cd5adbc0b046e35b018e39aed6e4bad6272a94b84  5d0efb8:tests/test_increment16c8c_db.py

08943b6efaa27264bd3d52392e5deb8f7b55d5c2a127cc3024d649fb0cedbcc6  62d3026:src/upms/analyzer.py
6224f612068f3358979f08aa790da30e253ae9e1645f309def41e83a9749c51b  62d3026:src/upms/overview.py
f4f67af64f1bb0d2e4da819654a5fd59c6e92586d0b1975673590b788ad0387e  62d3026:tests/review_mutants.py
cfd9a02936b12faf0dd6c8f52945d8e91f7ca17a4e65f4264970727716113017  62d3026:tests/test_increment16c8d_db.py

dab30ac7a7b925834f33a37e56123dda1cea43426dc57c1e87faea4d65c92283  25cb122:tests/test_increment16c8e_db.py
4c536dfea3fffdda8d599848ea7149ab6a4a09136f4cc087604cd9106cfc2df5  25cb122:tests/review_mutants.py
7e5a285790104aa830e2b9de2bfb4effbe64f8785fabfc8b0091a7e3bf3c36a5  96bffcd:tests/test_increment16c8e_db.py
bf57584d34fba31d3dcd76e01abef724017b3e8306149d38481748ecb8da07a6  96bffcd:tests/review_mutants.py
```

Authority was read from `R/workplans/active/`. Recomputed hashes:

```text
ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0  UPMS_Owner_Ratification_D207_Package_2026-12-03.md
508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md
d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6  UPMS_Architecture_Manual_Review_Candidate_6_34.md
d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d  UPMS_Retrieval_Method_D2_Candidate_1_18.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  UPMS_Pilot_Profile_Binding_Candidate_0_60.md
```

D-208 binds the newer authority despite older repository instructions and the candidates’ retained “PROPOSED” status lines.

## SERIOUS CHALLENGE disposition

**No new upstream SERIOUS CHALLENGE is established.** The findings below concern D4 implementation, evidence independence and unsupported closure/deferment.

SC-16C8C-01 remains the earlier **D4 adequacy question** about ordinary indexing lag making pages unavailable. A2’s report adds a claimed recurrence with approximately 200 unembedded spans, but does not supply the complete count/age/worker-progress trajectory needed to overturn the earlier disposition. D4 §10.10 still expressly permits `page_over_limits`. The expected failure does not establish a specification contradiction or authorize replacing required identities with counts.

The absolute workload needed to close T97 remains unresolved. No scaled annual workload is accepted by this review.

## Findings

### F-A16C8R-01 — High — The E5 tokenizer retains request text in a native cache

**Location:** B2 `src/upms/embedding.py:80–120,163–175,189–220`; `tests/test_increment16c8d_db.py:270–319,362–403`; Q4-6 and D4 §§9.2/16.

Turning off PyStemmer’s cache repairs that cache. It does not establish request-local text lifetime.

The dependency lock and installed metadata identify `tokenizers 0.23.3`. The verified E5 tokenizer file has model type **Unigram** and SHA-256:

```text
0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39
```

That version’s Unigram implementation owns a native string-to-token-strings cache. Its ordinary encoding path inserts input strings shorter than 256 bytes; the cache defaults to 10,000 entries. UPMS constructs the tokenizer without disabling this cache and retains its `Model` through `LocalModel`. These are source-based conclusions, not a memory experiment. [Unigram implementation](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/tokenizers/src/models/unigram/model.rs), [cache implementation](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/tokenizers/src/utils/cache.rs).

**Counterexample:** on a model with available cache capacity, offer an abandoned label containing a distinctive short word, or search that word. Tokenization retains its normalized piece in the model’s native cache after the request returns. `resident_texts` sees the Python tokenizer wrapper, but cannot traverse the Rust cache. Its empty result can coexist with retained request text.

The scan also runs after the offer **and subsequent search**, rather than separately after each operation as Q4-6 requests. A retention path cleared by the next request would escape it.

**Bounded repair:** disable the Unigram cache before any request-bearing `count`, `offsets` or embedding call; clear any already-populated cache when relevant. Preserve tokenizer/model semantics and concurrency safety. Add evidence that reaches this native owner, and scan after each operation. Retain explicit native-allocation limits rather than promoting a Python graph scan to whole-process absence.

### F-A16C8R-02 — Medium — CH-2’s expected heading paths still depend on production

**Location:** B2 `tests/test_increment16c8d_db.py:750–766,797–804`; `tests/test_reference_chunker.py:273–305`.

The separate ONNX execution and independently assembled header string are useful. For 55 reported version-2 windows, however, the expected heading path comes from production’s `chunks.split`.

Moreover, `layout_open` is recomputed from the candidate’s current disagreements. It is not a frozen list of independently adjudicated exceptions.

**Counterexample:** for a fixture already in `layout_open`, make production attach the wrong heading chain without changing the stored window’s byte boundaries. Both embedding and the expected-input builder consume that wrong chain. The recomputed vector still matches; storage-format assertions remain green.

**Bounded repair:** derive section containment and heading chains independently from source text and actual stored byte intervals. If a particular interval has unresolved normative meaning, identify that interval as unqualified. Freeze exception identities and reasons instead of allowing new candidate disagreements to select the weaker oracle automatically.

Credit the reported split accurately: **68 independently sourced heading-path windows; 55 model recomputations conditional on production’s heading paths**. F-A16C8-08 is not fully closed.

### F-A16C8R-03 — Medium — The copied-log command test does not exercise BK-3(viii)’s required recovery outcome

**Location:** `96bffcd:tests/test_increment16c8e_db.py:115–173`, particularly lines 135–145; E report’s proposed reading (1). The relevant stimulus and expectation originate in Claude’s version.

The first restore receives a data directory containing only the copied log. It fails during live-instance preparation with `live_instance_unreadable`. The test then deletes that directory, including the configured local log, and performs an archive-only restore.

**Counterexample:** a command that always rejects a log-only directory, and never implements an unproven recovery using its authentic copied log, passes this test. The later unproven restore demonstrates a different input state.

Evidence BK-3(viii) requires the copied log to pass the head comparison but fail as a **latestness witness**, taking the unproven branch. D4 §14.4 then applies the latest available log after acknowledgment. Refusing an unreadable directory does not demonstrate that provenance decision.

**Bounded repair:** retain the refusal test as a cutover-safety test. Add the copied-log provenance trajectory through the real command, keeping the copy available to recovery while denying it proof authority. Assert the unproven state, acknowledgment, applied recovery state and gap reporting. If the command cannot express that input, record an implementation/interface gap; do not redefine BK-3(viii) around current behavior.

### F-A16C8R-04 — Medium — Some missing deterministic backup evidence is incorrectly classified as provider- or owner-dependent

**Location:** E report; `96bffcd:tests/test_increment16c8e_db.py:368–421`; evidence §2 F-REMOTE/F-MULTI, BK-4 and BK-6.

The BK-6 test invokes the real writer and `backup.protection`, but does not verify the status and L0 consumers. The report says the daemon branch needs a real off-machine provider.

**Counterexample:** the protection object is correct while status drops its warning, L0 omits it or exceeds its budget, or a warned read is blocked. This test remains green.

F-REMOTE is explicitly a fake remote backend. `off_machine_stand_in` is a valid fixture boundary for the functional propagation test; a real provider is needed for provider qualification, not to construct this deterministic evidence.

Similarly, evidence §2 explicitly defines F-MULTI as a **fixture-only extension** with a second human and scope. Production’s one-human restriction does not, by itself, establish a new owner decision blocking that fixture.

**Bounded repair:** exercise F-REMOTE’s warnings through the actual daemon/status/L0 paths, including budget and nonblocking-read assertions. Implement the authorized F-MULTI fixture without changing production’s one-human contract, or identify a concrete fixture restriction requiring adjudication. Keep these rows partial until their consumer outcomes are observed.

### F-A16C8R-05 — Medium — W-28’s requested evidence-record assertion remains absent

**Location:** A2 report’s W-28 row; `5d0efb8:tools/study/records.py:68–81`; evidence W-28.

The factual observation is correct: `evidence()` has no dedicated node-loss-protection field. The stronger inference—that this necessarily prevents the requested assertion—is not established. The function accepts unrestricted `subject`, `property`, `result` and `limitations`; it is not a closed schema for protection claims.

**Counterexample:** an evidence producer can describe a one-node run as node-loss durable through those fields. None of A2’s added tests or mutants checks the emitted record against the deployment/protection state.

A builder’s prohibition on editing `tools/` explains a local work-scope boundary. It neither closes W-28 nor proves that adding a dedicated field is the only repair.

**Bounded repair:** identify the actual evidence-record producer and its representation of the protection claim; bind it to the observed one-node configuration, and test the emitted record with a false-claim mutant. If that requires a `tools/` change, assign it explicitly to the permitted integration scope. Do not substitute an assertion on a test-created dictionary.

The current closure ledger correctly changes W-28 to **partial**. That repairs the earlier deferral error, but does not supply this missing evidence.

## Assessment of the repairs

### A2

**Hub packing:** the `hit_end` change repairs the concrete F-A16C8-01 trajectory. It allows reuse after the small nonempty hit set has been packed. Borrowed hub lines still yield before hits, and the final serialized page is measured before acceptance. I found no new overflow or hit-loss path introduced by these six changed lines.

The new real-`get_context` test checks both layers, an oversized checkpoint, the retained hit, no omitted retrieval hit, additional hub lines and the content bound. Builder logs show the old condition failing at `assertGreater(len(hub), 1)`.

**T97 clocks:** the database override is installed before instance connections open. Explicitly placing the test schema ahead of `pg_catalog` makes the four unqualified SQL time functions use the injected clock. Canonical commit timestamps, on which the tracked retention records depend, therefore age before maintenance runs. Seconds-based offsets avoid calendar-day/DST distortion.

The stated exclusions are material limits, but do not invalidate this **bounded retention witness**:

- The inspected functions pinning `search_path` do not read these clocks.
- The four prebound DDL defaults concern staging, backup pins, restore state and index requests, not the four retained-record kinds.
- Unpatched Python projection/token clocks prevent a claim that the whole application experiences a coherent simulated year.
- Monotonic leases and runtime deadlines remain real; this test does not qualify their annual behavior.

The revised expected identities and monotone retained sets are substantially stronger than rewriting timestamps afterward. Monthly maintenance calls exercise real owners, but do not establish continuous daemon scheduling.

**T97 remains partial.** The ordinary test uses 200 events per month and `BURST = 0`. The 1,000-deletion run is separately recorded at an earlier test digest. It supports that earlier burst trajectory, not an unqualified pass of the final default test or the full pilot-year workload.

**Release cleanup:** the revised mutant reaches the intended retention assertion. Its recorded failure is:

```text
AssertionError: False is not true : ('T97 retention', 4, 'release', 5)
```

The injected privileged trigger is confined to the mutant; production grants are not weakened.

**X24:** the recount is independent of the producer’s `selected_tokens` value. It reconstructs search memory size from released excerpts in JSON and rendering, and expansion size from released rendering, using the common reference tokenizer. A shared tokenizer is appropriate for the governed unit. The positive total prevents a constant-zero pass; the mutant records `0 != 25 : search`.

### B2

**Rendering:** `_retrieval_text` now carries coordination modality and act state. Interpretation/rendering hits retain their existing `interpretation, unconfirmed` qualification; ordinary exact and similarity hits retain their route labels; decisions retain their separate decision status/labels as well as coordination state. No new qualification defect was established in these producer paths.

The same renderer participates in row sizing and final page measurement, so the added text is charged. The new test covers commitments across pages and both layers, including a status transition. It does not itself cover every kind; the assembled suite should combine it with the existing kind/status matrix.

**PyStemmer:** passing cache size zero is the documented way to disable its word cache. The installed extension’s documentation confirms this. The algorithm selection remains `"english"`, so no stem change is intended. Exact token/stem equivalence and performance remain run obligations. The repair does not justify an analyzer-version change on its own.

**Other caches:** the inspected Jieba path uses its fixed dictionary with `HMM=False`; fallback analysis builds local results; analyzer regex patterns are static. I established no additional request-text cache in those paths. Native tokenizer retention is established by source inspection in F-A16C8R-01. ONNX/native allocation residue, other extension internals and foreign-module caches remain unqualified.

**Q4-6 scan:** its native and foreign-module limitations are honestly stated, but consequential. They cannot be used to close the universal cache claim. The additional “after both operations” limitation should also be recorded.

**Five round-two mutants:** the retained B logs show intended assertion failures for all five: retrieval qualification, committer text retention, PyStemmer cache retention, version-2 header/vector equality, and illicit stored heading text. The heading-record mutant now decodes a valid locator and fails the content-type assertion. These are inspected builder results, not independent reruns.

### E

| Branch | Assessment |
|---|---|
| **BK-2 allocation reserve** | Drives real writer/admission logic and checks refusal, unchanged inventory/log head, empty staging and preserved target copy. Sparse filling tests logical allocation accounting, not physical-disk exhaustion or latency. The stalled-upload branch remains absent. |
| **BK-3 coverage/history/session ending** | Drives real restore and read owners; explicitly checks the restore identity, interval, rendered line and ended session. Useful evidence. |
| **BK-3(v)** | Exercises the real `restore.begin` proof decision with a local log behind the replica head. Correctly bounded to the library path; command coverage remains missing. |
| **BK-3(viii)** | F-A16C8R-03. The proposed replacement reading overreaches. |
| **BK-4 visibility** | Separately tests restriction-tag refusal and a read-disabled grant, with absent/readable controls and direct-owner access. This is stronger causal discrimination than combining two restrictions alone; the combined tagged/disabled case is also present. |
| **BK-4 unresolved review** | Exercises real review and verifies that clearing restore-review containment does not remove unresolved-entry containment; a subsequent operation is refused. |
| **BK-6** | Writer verification failure, successful verification and stale-copy computation are useful. The off-machine stand-in is sound within the fixture. Status/L0 propagation remains untested here, not provider-blocked. |
| **BK-11(d)** | Killing the actual daemon after owner rename and before service renames is a valid additional crash witness for the deployed ownership. It checks resumed completion, credential invalidation and token rejection. It does not alone replace BK-11(d)’s authentication-order trace/mutant or the broader C1/custody matrix. |

E’s seven nonsocket mutant summaries contain assertion failures consistent with their intended properties. Its private runner nevertheless classifies any one-test nonzero exit as a kill and retains only a shortened exception. The two repaired socket controls are recorded as passing, and their mutants as `assertion-killed`; that runner proves a test-body assertion failed, not which assertion. Preserve full tracebacks and intended-assertion attribution on the final rerun.

The original socket “kills,” when their controls failed, receive **no credit**.

## Earlier finding dispositions

| Earlier finding | Closed? | Disposition |
|---|---|---|
| F-A16C8-01 | **Yes, within reviewed scope** | Post-packing reuse repaired; targeted builder failure inspected. |
| F-A16C8-02 | **Yes, within reviewed scope** | Retrieval qualification repaired; both-layer/pagination evidence added. |
| F-A16C8-03 | **Partly** | Invalid clock method and overstated closure repaired. Full T97 workload remains unqualified. |
| F-A16C8-04 | **Yes for its two named examples** | Cleanup and heading-record mutants now reach their intended assertions. This does not certify every runner or mutant. |
| F-A16C8-05 | **No** | Python text scan improved and PyStemmer cache repaired; native tokenizer retention remains. |
| F-A16C8-06 | **Yes, documentary diagnosis** | F-16C8D-02 explicitly withdrawn. Sol’s startup evidence is outside this acceptance. |
| F-A16C8-07 | **Yes, deferral error** | Current ledger calls W-28 partial. Missing record evidence remains F-A16C8R-05. |
| F-A16C8-08 | **No** | Broader recomputation added, but 55 version-2 expected heading paths remain production-derived. |

The inspected current ledger has SHA-256 `fcf5583d00b0598383446e98b5baec5a17c34ab33755a8cae5e632cb4eb53b4d`. It also explicitly says its additional Audit C/Q4-6 count correction is not yet incorporated. Aggregate closure is not independently established.

## Verdicts

| Subject | Verdict | Basis |
|---|---|---|
| **A2** | **NO-PASS for the complete repair request** | The production packing repair and revised bounded evidence are sound; the explicitly requested W-28 evidence-record assertion/mutant remains missing. T97 is correctly partial. |
| **B2** | **NO-PASS** | Native tokenizer text retention and incomplete CH-2 oracle independence. |
| **E** | **NO-PASS** | BK-3(viii) substitutes a different recovery trajectory; deterministic BK-6 consumer evidence is missing and incorrectly provider-deferred. Other branches merit the bounded credit above. |

These verdicts do not reject every submitted change. They withhold completion of the requested repair/evidence packages and do not constitute owner acceptance.

## Merge readiness and required runs

No merge was performed. No incompatible production intent was established between the reviewed edits, but a conflict-free textual merge would not establish behavioral compatibility.

The assembled suite must cover:

1. **All three overview contributors:** 8a’s committed-time/observed-time projection changes, 8c’s packing/reuse, and 8d’s longer qualified text. Test oversized checkpoints with zero, one and many hits; both layers; continuation exhaustion; exact omission counts; requested bounds and remaining allowance; decisions and renderings.
2. **8b search/index paths with 8d analyzer changes:** English, Chinese-with-Latin and `und` token streams; E1 build/query agreement; deferred language processing, restore/containment and manifest exclusions. Verify identical stems/positions and the affected timing envelope after cache changes.
3. **8b plus 8c search accounting:** preserve continuation/`plan_ref` validation, compact recovery tokens and `selected_tokens` recounting together.
4. **Mutation registry integration:** preserve every branch’s appended definitions, check anchors on the assembled source, and rerun with passing unchanged controls and full intended-assertion records.
5. **Backup assembly:** run repaired E socket controls and mutants at pinned final bytes; add BK-3(viii)’s actual provenance trajectory and BK-6 status/L0 consumers. Retain BK-11’s separate ordering evidence.
6. **Remaining scope:** W-28’s real evidence producer; independent CH-2 headings; native-cache lifetime evidence; T97’s final-candidate burst and owner-bound annual workload.

Inspected builder evidence includes A2’s 16-test module and 387-test regression; B2’s 11-test final modules and a 1,023-test regression with **two errors and 101 skips**; E’s 17-test module with two socket skips, followed by two passing repaired socket controls. B2’s errors were the two `RoundTwoMirror` socket cases. Those errors/skips and the other 23 A mutants not rerun under the revised runner remain explicit execution gaps.

Selected execution-record hashes:

```text
eaa0cae6a1205a0513efb00f62e906be4ecda824abef646835b10325b7846236  A r2/module.log
2dfacbec40c30b67fceee5b2ee314ae3b9d589eaa8c4d5338d16b3dd465ccd3c  A r2/mutants.log
8ed5e56fa28dff61b560aac2cd18be4ee7168049e2003cf46f2789adb6adba03  A r2/t97-with-burst.log
71d4b7d9b84aa178d4a9b750e38a18780f196398ed8bf43ad64822ecbcd49cbe  B r2-final.log
e997221412ad23a1d3b06b2390d08a3b9a54dc3524b341611177b61d4a3349ca  B r2-mutants.log
648e7fe837e67fdfbeb9eca894310a647892120385790a7c22f3450b6d2da5bd  B r2-mutants-residue-final.log
35dbebe5d95c8bf17d804984291fbedfead2c4c82c748b654c835fa4b44dcde5  E mut9-final.log
36fcdf929f5c3df22548ff652c16eeec8fc041e6e323b91d211adf92499b859e  E run10-final-module.log
b0a70b42ce898c3f53bfbf655f65d848eb8100474fa37a51ff59f82e5ee2f8b6  F socket-controls.log
28731168584d71dd8b38fa12d2ce872c55d1f9d4e7df058a7a8b2660505843e2  F socket-mutants.log
```

A/B/E paths are relative to their respective report directories; F paths are under `.dev/wt8f/.dev/wip/s8f/`.

## Required disclosures

**Material findings:** F-A16C8R-01 through F-A16C8R-05 above. No delegated findings exist. The native tokenizer finding came from inspecting the production binding, pinned tokenizer/dependency identities and upstream implementation.

**Realized results and null envelope:** this work reviewed reported synthetic test/mutation results and prepared implementation-review evidence. It produced no new runtime results. Examined areas were the named changes, relevant enforcing owners, tests/oracles, selected execution records, dependency cache behavior, authority and merge interactions. Materially unexamined areas include actual process memory, native ONNX residue, provider/hardware qualification, complete annual workload behavior, the full backup matrix and the final merged executable. Materiality was judged by text custody, recovery provenance, retention, qualification preservation and truthful closure. No retention/projection change was made. Repository persistence is left to the capturing custodian.

**Variants:** three requested change families were compared: A repair, B repair and E tests; E was inspected both as authored and after Sol’s two test repairs. Nine substantive Git snapshots were consulted, plus ancestry identities. Nineteen targeted mutant definitions/results were examined: five A, five B round-two and nine E; three additional older B residue/ordering reruns were inspected. None was executed. Selection followed the requested package and counterexamples, not favorable outcomes. No held-out data were used. Builder records show post-result test revisions, two T97 burst settings and revised CH-2 expectation construction; complete earlier trial counts are unavailable. These are review-scope counts, not the total development search.

**D1/D2 tensions:** no independent D1 acceptance or scientific-adequacy judgment was made. X24 accounting relies on D2 1.18 §2, with D4 R-33’s concrete counting rule. Searches covered 1,366 local active/archive/history Markdown records using current and predecessor D2 filenames/revisions, `selected_tokens`, `C_ref`, `R-33`, SC-R10-A/B and F-D207-R3-01. Search matches were locators, not full semantic reviews.

The inspected records retain these dispositions:

- **SC-R10-A/B:** semantic history records the accounting/cap revisions and D-191/D-192 ratification. The ratification record is authored as Claude’s recording of Sam’s decision; it preserves separately routed recovery obligations. Current D4 continues to state structure-overflow limits.
- **F-D207-R3-01:** Astra’s round-three review binds it to D2 1.18 §10.8 and labels it low, nonblocking editorial residue. Claude’s D-208 record explicitly carries it forward to the next revision. This review does not close it.

Native issue services were not accessed; their coverage is unknown. No complete absence-of-tensions claim is made. Memory supplied a review checklist only; current judgments were rebound to inspected sources.

