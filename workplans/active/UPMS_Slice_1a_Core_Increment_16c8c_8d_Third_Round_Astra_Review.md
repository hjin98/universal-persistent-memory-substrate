# UPMS Increment 16c-8c and 16c-8d Third-Round Review (Astra)

**Reviewer:** Codex, GPT-6, OpenAI family, AI. Astra is the requested designation; this session does not expose an Astra-specific backend identifier.  
**Harness:** Codex API agent; read-only shell/Git inspection and upstream source retrieval.  
**Date:** 6 December 2026.  
**Protocol:** SSDP 7.2.1.

**Verdicts: A3 NO-PASS; B3 NO-PASS for evidence defects.** The tokenizer repair itself is supported, and CH-2’s circular oracle has been removed within the explicitly qualified scope.

No files were written, created, renamed or deleted. No tests, probes, mutants or application workloads were run. No agents were launched. This review is outside Claude’s model family; shared specifications, fixtures and dependency implementations remain common-mode limits.

## Identity and authority

`R` denotes `/home/samjin/agent-skills/universal-persistent-memory-substrate`.

All five supplied hashes matched recomputation:

```text
0a3ddce36b7661b18c7de727d9a766bf856f60d3e63ecbd20163af74b3b030b0  .dev/wt8c/.dev/wip/c8c/REPORT-r3.md
0a4bf101980fa8f3a7a4f3bc1208634d34ed7e1b1b48c66bc0ac6cdfeeac5469  .dev/wt8d/.dev/wip/c8d/REPORT-r3.md
7de56ca3a2f36b78c9365ef6b52825cf008eb661d91a29c29756c0bee9605ce0  .dev/runs/c16c8c3/brief.md
b73866298d90b368070fe09d80347ad7e76e036ac06d575f949601cbb9579187  .dev/runs/c16c8d3/brief.md
9eba399c76e5c69c785ebc5c1c990dc175cf393b4d556d683b64a0dabcc71a13  .dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Increment_16c8c_8d_Repairs_8e_Astra_Review.md
```

Both worktrees were clean at their requested candidates:

```text
A3 baseline   5d0efb8c0b7b778ea0786a4449d44f442e02421d
A3 candidate  653642c58d5bc045e073d282e3ceb79faf9a13f6
B3 baseline   62d3026e5f3f391adf74f472dd72a3c92384f74e
B3 candidate  2a587aa9dc8217a91f54a6162f30e16f31f61722
```

Recomputed changed-file hashes:

```text
A3:
6c3d7905f2e6daf87362c6030b3ba51be7c3e3644268bf8603b0bb7602f211fc  tools/study/records.py
f714317734b9b6db149beae7f0e9af178166e4409d05d2c992dc3471e6076288  tools/study/README.md
df0dd2086d1f0020a6d35af1ec51493f641e6255c193e0b6e92a93f0ff6bf5ae  tests/test_increment16c8c.py
74e7160ca2eb0cdc13f63fbdb529fa4e3b7c765371edae28679bc5fcfa716dab  tests/test_increment16c8c_db.py
f9fb93f15f9ca62f8afb7fd125c4ebf8beb6640eb163ab5db2fe97ebb9ea264a  tests/review_mutants.py

B3:
48bc8939c50fbb743ccc81a97ece6d67860430fc3a665908cb6d484182080ce2  src/upms/embedding.py
01e2eff204d218017a6d670c97069a98e86248c29a0749bacffa25ff95b1e3e5  tests/test_increment16c8d.py
bd3416bc32ad34bdd3f5d42b9687c26111ab14321d58f02017f733711f34ecc4  tests/test_increment16c8d_db.py
7f24c1929999df93d4a1a5b0506bfc507a05ecc9859eac6a85a96702ae5bb136  tests/review_mutants.py
```

I verified D-208’s ratification record and its D4 0.77/evidence 1.79 bindings:

```text
ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0  UPMS_Owner_Ratification_D207_Package_2026-12-03.md
508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md
d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md
```

D4 0.79 and evidence 1.81 were available in the worktrees, with hashes `ab13f7e63ffcba109a285e4f145b245d42468754a8e8ba18effb17e885459ebc` and `48a8a37539651fa5485e195cd62c938b6b1c731c0dd3dd29f3e1698ac85bb0ec`. Owner Questions 29 still says nothing is decided. I found no ratification of those revisions in the inspected owner records; their reference parser is evidence, not accepted-current authority.

## SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE is established.** The defects below belong to D4 implementation, evidence and reporting. They do not justify changing the protection or request-retention contracts.

## Findings

### F-A16C8T-01 — Medium — W-28 still permits contradictory durability claims and rejects truthful limitations

**Location:** [A3 `tools/study/records.py:69`](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8c/tools/study/records.py:69), especially lines 71–72 and 91–98.

The structured fields correctly derive `unclaimed` from an observed `none` row. The free-text fields remain an alternative claim surface.

**Counterexample, derived statically:** use the ordinary passing evidence inputs and the actual one-node protection object, with:

```text
property = "Acknowledged commits survive destruction of the primary machine"
result = "pass"
```

The expression matches neither phrase. The producer emits that affirmative property and `result: pass` alongside `node_loss_durability: unclaimed`. A reader receives contradictory claims.

Conversely:

```text
limitations = ["Node-loss durability is not claimed"]
```

is rejected solely because it mentions node loss. This is a new false refusal of the truthful limitation W-28 needs to express. Failing or gap records mentioning the subject are similarly affected.

The README discloses the paraphrase limitation, but disclosure does not satisfy this request’s requirement to refuse false claims in every claim-bearing field.

**Bounded repair:** give W-28’s protection claim a constrained representation and generate its claim-bearing prose from the observed state. Preserve truthful negative, failed and unobserved outcomes. Do not pursue closure by continually extending a blacklist. Add actual CLI-output checks for both counterexamples.

### F-A16C8T-02 — Medium — The native scan can report zero despite a detectable retained key, and overstates allocation provenance

**Location:** [B3 `tests/test_increment16c8d.py:74`](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8d/tests/test_increment16c8d.py:74), particularly lines 97–115; `tests/test_increment16c8d_db.py:393–400`; report lines 22 and 30.

**Counterexample 1: internal block boundary.** Place a key at `mapping_low + block`, preceded by zero. The first block excludes that start because overlap starts belong to the next block. In the next block, `found == 0` but `at != low`; neither standalone-count expression includes it. The key becomes “embedded,” so the asserted standalone count remains zero.

A positive control elsewhere does not detect this hole.

**Counterexample 2: unreadable mapping tail.** A read exception breaks out of that mapping without reporting incomplete coverage. Other mappings can satisfy the byte-count threshold and positive control. The result still looks like a completed negative scan.

**Interpretation defect:** a preceding nonzero byte does not establish that a buffer is freed. A live longer buffer yields the same classification. Moreover, `memory.read(size)` copies mapping contents into a Python bytes buffer; the scanner avoids constructing a separate contiguous *needle*, but is not a non-copying observation mechanism.

Thus the reported embedded hits establish occurrences under this heuristic, not their allocation owner or lifetime. “Freed native buffers” is an inference presented too strongly.

**Bounded repair:** retain the preceding byte across block boundaries; report expected versus scanned ranges and unreadable/short-read gaps; add boundary and read-failure controls. Describe embedded hits as **ownership/liveness unresolved** unless separate instrumentation establishes otherwise. Keep the native-allocation limit open.

This finding does **not** establish that the repaired Unigram cache still retains entries. It blocks acceptance of the scan as currently characterized.

### F-A16C8T-03 — Low — The report incorrectly says resizing clears the cache

**Location:** B3 `.dev/wip/c8d/REPORT-r3.md:18`.

Tokenizers 0.23.3’s `resize` updates capacity and calls `shrink_to`; it does not remove existing entries. Clearing is a separate operation. A populated cache resized to zero can retain its previous entries. [Pinned cache implementation](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/tokenizers/src/utils/cache.rs)

**Bounded repair:** issue a report correction. Removing `_clear_cache()` is equivalent for this constructor because its newly deserialized cache is empty—not because resizing clears it. Preserve both calls for the stated disable-and-clear behavior.

This is nonblocking for the current production implementation.

## A3 assessment

The new test uses the real in-process status handler, passes its protection object into `study.main(["evidence", ...])`, and reads the actual `result.json` or `failure.json`. **The output is not a test-built substitute.** It exercises the CLI implementation, although not a separately launched command process.

The binding is conditional on the supplied status object. The producer neither acquires status itself nor authenticates its provenance. That disclosed trust boundary does not invalidate the test’s real-status trajectory, but forbids treating arbitrary caller-supplied protection JSON as independently verified observation.

All three retained mutant tracebacks reach their intended assertions:

| Mutant suffix | Recorded failure |
|---|---|
| `claim_shown` | `('none', 'claimed') != ('none', 'unclaimed')` |
| `prose_claim_emitted` | `(0, None) != (1, 'ValueError')`, for all three tested fields |
| `inconsistent_protection_accepted` | Expected `ValueError` not raised |

The general runner’s new copying branch is restricted to `../tools/study/` targets. Existing source, test and egress target branches retain their previous behavior. Copying tests selects the overlay working directory, and the overlay precedes the original repository on `PYTHONPATH`; this supports importing the mutated study module.

**No new effect on other mutant categories was established by inspection.** However, the general runner never passed its 16 pre-existing broken anchors. The successful private runner copied all of `tools/`, so it does not empirically qualify the general runner’s narrower copy behavior.

The final executable hashes match the retained A3 logs: 137 tests reported OK with one expected failure; three study-record mutants and their control also passed their recorded checks. These remain builder results.

**A3: NO-PASS. F-A16C8R-05 remains open through F-A16C8T-01.**

## B3 assessment

### Tokenizer repair

The two calls operate on the shared native model through the Python binding’s write lock. Capacity zero prevents new cache insertion; clearing removes previous entries. These are real exposed methods in the pinned version, despite their underscore prefixes. They are acceptable as a **version-pinned dependency**, not a promise of compatibility with future tokenizers releases. [Python binding](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/bindings/python/src/models.rs), [cache implementation](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/tokenizers/src/utils/cache.rs)

Missing methods raise ordinary Python exceptions inside `Model.__init__`’s guarded block, producing `payload_unavailable` with reason `embedding_model`. `LocalModel.get()` publishes the model only after construction succeeds, under its lock. There is no inspected fail-open path.

Tokenization semantics are supported by two complementary routes:

- Source inspection shows cached results are copies of the same deterministic encoding result; disabling this memoization does not change vocabulary, normalization, segmentation or offsets. [Unigram implementation](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/tokenizers/src/models/unigram/model.rs)
- The final-hash regression log records **804 encoding comparisons over 201 texts**, two passes, with and without special tokens, comparing IDs, offsets and attention masks, plus count/offset checks.

That is strong bounded evidence, not an exhaustive empirical proof over every input or runtime.

Q4-6 now scans immediately after the offer and immediately after the search. The second text scan includes the earlier label. The final log records zero standalone hits, with embedded counts `[0]` after offer and `[0, 2]` after search. Their interpretation remains limited by F-A16C8T-02.

### CH-2

The expected heading path no longer calls production’s chunker. The split is accurately reported:

| v2 windows | Expected-chain source | Credit |
|---:|---|---|
| 76 | F-STRUCT at matching byte intervals | Independently sourced chain |
| 21 | Reference structure over stored intervals | Independent of production; reference-reading qualification |
| 10 | Frozen chain, crossing reference regions | Unqualified |
| 16 | Frozen chain, different heading readings | Unqualified |

The 83 v1 vectors are recomputed from stored bytes, with five frozen layout exceptions.

Generating an exception inventory from production once is acceptable **as a disclosed baseline inventory**. It does not independently validate the captured chains. Here, new unmatched intervals fail, stale exceptions fail, and the 26 captured chains are explicitly unqualified. This removes the earlier automatic expansion of the weaker oracle without laundering those chains into conformance.

The fence mutant now fails at `('section_with_fence', 2, 1)`. The old test passes under that same mutation, demonstrating the repaired discrimination.

All three B3 round-three mutants reach their intended assertions; the four retained round-two Q4-6/CH-2 reruns also show intended failures.

The broader regression is **not green**: 1,042 tests, two socket-creation `PermissionError`s in `RoundTwoMirror` setup, 101 skips and three expected failures. These errors do not demonstrate a tokenizer regression, but their tests provide no acceptance evidence.

**B3: NO-PASS for F-A16C8T-02’s evidence defect.** No new production regression was established.

| Earlier finding | Closure |
|---|---|
| **F-A16C8R-01** | **Closed for the named pinned Unigram cache defect and operation-order omission.** Universal Q4-6/native-memory qualification remains open. |
| **F-A16C8R-02** | **Closed within the stated qualified scope.** The 26 pinned chains remain unqualified; CH-1/OQ29 and complete CH-2 conformance are not closed. |
| **F-A16C8R-05** | **Not closed.** See F-A16C8T-01. |

## What needs a run

1. Revised W-28 CLI-output tests covering false paraphrases and truthful negative/fail/gap records, followed by its mutants and affected study regression.
2. Scanner controls at internal block boundaries, short reads and unreadable ranges; then per-operation Q4-6 and native-cache mutants.
3. Missing/raising cache-method construction tests confirming the public error and absence of a published model.
4. The general mutant runner’s actual study-overlay path after its anchor blockers are resolved, with representative existing mutant categories.
5. Socket-dependent regression in an environment permitting those sockets; relevant skipped cases and final assembled regression before integration acceptance.

Repeated runs cannot independently qualify the 26 frozen chains; those need the governing semantic disposition and corresponding oracle update.

## Required disclosures

**Material findings:** F-A16C8T-01 through -03 are the material findings from this review. No delegated findings exist. No additional scientific result was established.

**Realized results and null envelope:** I reviewed retained test, mutant and regression results and prepared review evidence. I examined the two pinned diffs, their relevant callers, package reports, selected probes, native dependency source, authority bindings and full targeted failure tracebacks. I did not execute anything, qualify other processes/native libraries, measure performance, establish allocation liveness, resolve CH-1/OQ29, or review Sol’s 8f implementation. Materiality was judged by false protection claims, request retention and oracle independence. The captured response is the review artifact; repository persistence remains with the authorized integrator.

**Variants:** This review compared two baseline/candidate pairs and inspected six round-three mutants plus four round-two mutant reruns—ten distinct mutant definitions, not ten independent experiments. The two old-test controls overlap those mutations. Builder-reported exploration included three native-witness designs, one subsequent scan-classification revision, one CH-2 mutant candidate, and an A3 test correction after observing a mutant result. Selection favored owner-reaching, discriminating evidence. The fixed corpus was reused; the report states no held-out data. Earlier search history is incomplete, so these counts are bounded to this package.

**Accepted D1/D2 tensions:** No consequential judgment here relies on a D1 scientific claim or D2 numerical/evaluation rule. The operative judgments use D4/evidence contracts and pinned dependency behavior. I inspected the prior review, D-208, relevant D4/evidence clauses and OQ29’s proposal status; I did not perform a project-wide D1/D2 tension search or access an external issue tracker. This is not a claim that no such tensions exist.

Historical memory informed review presentation only; current identities and conclusions were checked against the supplied package.

