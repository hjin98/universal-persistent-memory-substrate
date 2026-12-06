# UPMS Increment 16c-8c and 16c-8d Fourth-Round Review (Astra)

**Reviewer:** Codex, GPT-6, OpenAI family, AI. Astra is the requested designation; this session does not expose an Astra-specific backend identifier.  
**Harness:** Codex API agent; read-only shell/Git inspection and upstream source retrieval.  
**Date:** 6 December 2026. **Protocol:** SSDP 7.2.1.

**A4: NO-PASS. B4: PASS with recorded limits.**

No new upstream **SERIOUS CHALLENGE** is established. The remaining blocker concerns D4 evidence-record construction.

No files were written, created, renamed or deleted. No tests, probes, mutants or application workloads were executed. No agents were launched. This review is outside Claude’s model family; shared specifications, fixtures and dependency implementations remain common-mode limits.

**Identity and authority**

`R` denotes `/home/samjin/agent-skills/universal-persistent-memory-substrate`. All five supplied hashes match recomputation:

```text
69993c9023b98fe3424a1f986d658933878b1fc21eb2770e86190075b585de08  .dev/wt8c/.dev/wip/c8c/REPORT-r4.md
bd4fd3d25cbb9843377da917492283a657167aefb4162c695f0c541417061268  .dev/wt8d/.dev/wip/c8d/REPORT-r4.md
88d0d0fee5cbbea164672fcb1485e832746d5db142bd904f18db8d8bb918f641  .dev/runs/c16c8c4/brief.md
97dbfb7bd23d1d574f4b1131f493501e462e13eeed38bda5ac6e06b16e73daa4  .dev/runs/c16c8d4/brief.md
26de46fdd47ea6d4579cd07a5a38677f96acfebef8530632298cb9c40681b8d4  .dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Increment_16c8c_8d_Third_Round_Astra_Review.md
```

Both candidate worktrees were clean:

```text
A4 baseline   653642c58d5bc045e073d282e3ceb79faf9a13f6
A4 candidate  7d7cc510c6bfaa5c394a77cdc1791a1bd58f969f
B4 baseline   2a587aa9dc8217a91f54a6162f30e16f31f61722
B4 candidate  db74a62cb47253a28661cea92db2e7d92e7dd7fd
```

Recomputed candidate-file hashes:

```text
A4:
c185a164168fa476788f3bb864201c3283e5b280807202833945ca76d9f77481  tools/study/records.py
7711bf83f3d878acb4edd4a7c706cb39ee1aeca2feb665c7f43c7ee9fd5e3723  tools/study/README.md
2ee27eb9a534157192b6e93c433f054a33cd640e60c6f275657a3ef05f3a6c08  tests/test_increment16c8c.py
9f9ddd49bebe7153a18bf81a0c012baedaf5972c00415eae357107bde0d01971  tests/test_increment16c8c_db.py
fffb58cd51a32750ec6378348c7c7d046ed3a4c4d3e3d614286ef29722b5d2fd  tests/review_mutants.py

B4:
64f4d0186006871123fb76163f68e10e77d0149f2802cc004a3591c82c1e2f05  tests/test_increment16c8d.py
38d07d00481773fe373b429e8a872ff45d6b8b80a1b3d178a236eb08b7d66bdc  tests/test_increment16c8d_db.py
dbc61df418e1607f604a82336643052548608ad3fc827247f6b55277727195bf  tests/review_mutants.py
48bc8939c50fbb743ccc81a97ece6d67860430fc3a665908cb6d484182080ce2  src/upms/embedding.py (unchanged)
```

The executable hashes match those retained in the relevant round-four logs.

I reverified D-208 and its D4/evidence bindings from `R/workplans/active/`:

```text
ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0  UPMS_Owner_Ratification_D207_Package_2026-12-03.md
508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md
d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md
```

The operative clauses are D4 §24 R-10 and evidence W-28, Q4-6 and §7. D-208 accepts no implementation. I found no 0.79/1.81 ratification in the searched owner-ratification/decision files.

**F-A16C8Q-01 — Medium — Protection records still emit contradictory durability claims**

**Location:** [A4 `tools/study/records.py:99`](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8c/tools/study/records.py:99), particularly lines 116–118; [CLI serialization at line 162](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8c/tools/study/__main__.py:162).

**Counterexample, derived statically—not executed:** take the passing `NodeLossEvidence.emit` packet and its genuine one-node protection object. Omit caller subject/property, as required, but supply either:

```json
{
  "oracle": "The drill confirmed that every acknowledged commit survives destruction of the primary machine"
}
```

or:

```json
{
  "limitations": [
    "Protection covers destruction of the primary machine without losing acknowledged commits"
  ]
}
```

Both strings are copied unchanged into the successful `result.json`, beside:

```json
{
  "result": "pass",
  "protection_row": "none",
  "node_loss_durability": "unclaimed"
}
```

The generated denial does not remove the affirmative claim in the same evidence tuple. No forged protection object is necessary. Removing the blacklist also restores previously rejected explicit node-loss claims through these fields.

The missing-object route remains a second manifestation of this boundary problem: a caller can supply a deployment-protection subject, affirmative property and passing result while receiving `not_observed`. Disclosure makes that limitation visible but does not qualify the record for W-28.

**Bounded repair:** make the W-28 producer and its consumers distinguish protection evidence structurally. Require an observed protection object for an observed deployment-protection result; represent missing observation explicitly as an unobserved/gap protection record. Generate the protection claim and its explanatory oracle/limitation text from constrained inputs. Preserve arbitrary supplied prose separately as attributed input, outside the validated claim tuple. General records must not qualify as W-28 evidence.

This does not require recognizing every deployment-related sentence in arbitrary general records. It requires preventing general records and unchecked annotations from serving as validated protection claims. Add CLI-output counterexamples for both fields and omitted observation; do not revive a growing phrase blacklist.

**A4 assessment**

The repair makes several sound changes:

- Non-null caller subject/property values are refused regardless of wording.
- The truthful limitation “Node-loss durability is not claimed” is accepted.
- Failed and gap cases with a replica produce `unclaimed`.
- Missing observation produces `not_observed`.
- Inconsistent row/synchronization combinations are refused.

Thus the specific truthful-negative refusal is repaired. These representable outcomes do not establish that every arbitrary truthful caller property is accepted: protection records intentionally replace caller properties.

Two report qualifications matter:

1. “Refused by presence” is slightly inaccurate: explicitly supplied JSON `null` is accepted because the test is `is not None`. It cannot inject caller text and is not a separate blocker.
2. Subject/property depend on the row; only the node-loss status and statement depend on the final result. A failed replica case still names the positive durability property, with `result: fail`. That is a coherent failed-property tuple when read together.

All five targeted A4 mutant tracebacks reach their intended assertions. They discriminate subject/property refusal, truthful-limitation acceptance, structured claim generation, failed/gap handling and consistency checks. **None discriminates the surviving `oracle`/`limitations` claim route.**

Retiring `c16c8c_r3_prose_claim_emitted` is mechanically appropriate because its blacklist anchor disappeared. It is **not sufficient evidence retirement**: the protected capability needs replacement tests covering the complete claim surface.

Retained evidence reports five targeted tests passing, five intended mutant kills, four study-mutant kills with two controls, and 140 regression tests passing with one expected failure. These are builder results, not fresh reviewer executions. The general mutant runner and socket-dependent W-28 trajectory remain unqualified by this package.

**B4 assessment**

The scanner repair is correct by inspection for its declared mapping-based, fixed-key scope.

At [B4 `tests/test_increment16c8d.py:123`](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8d/tests/test_increment16c8d.py:123), `owned = min(block, high-at)` bounds each block’s starting positions. Lookahead supplies the bytes required to match boundary-spanning keys. The preceding byte comes from `data[owned-1]`, so a start at the next block’s offset zero receives the correct classification.

This also removes the old mapping-tail double count: reaching the mapping end during lookahead no longer grants the preceding block ownership of the next block’s starts.

Failed and short reads are recorded; `complete` requires both no failures and equal scanned/expected counts. Default strict mode raises on incomplete coverage. Non-strict counts remain explicitly incomplete. An unread preceding byte is treated conservatively as zero, and the accompanying read failure prevents a complete-negative result.

The controls discriminate the repaired defects:

| Control | Evidence |
|---|---|
| Zero/nonzero preceding byte at internal boundaries | Exact standalone/embedded counts; boundary mutant fails |
| Key straddling a boundary and key at range start | Exact count of one |
| Whole-process key at its own mapping’s 64 MiB boundary | Exact mapping assertion and count; boundary mutant fails |
| Simulated EIO and short read | Strict rejection plus exact failure inventory |
| Short-read bookkeeping mutant | Fails the failure-inventory assertion |
| Missing/raising cache hooks | All four fail-open mutant cases fail at the expected exception assertion |

The **tail double-count correction lacks a dedicated regression placement** where remaining mapping length falls between `block` and `block + longest`. Its correctness is supported statically; record that evidence limit and add the targeted control.

The revised wording correctly leaves embedded-copy ownership and liveness unresolved. “Standalone” remains an allocator-dependent byte heuristic. Coverage is over writable mappings enumerated at scan start, not an atomic process snapshot or proof of allocation provenance. Scanner-created copies, other processes and other native subsystems remain outside a universal retention conclusion.

The [construction test](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8d/tests/test_increment16c8d.py:333) exercises the real `Model` exception boundary and `LocalModel.get()` publication path while substituting the cache-hook dependency. It checks two attempts per failure case, exact public error fields, no explicit cause, no model publication and successful publication in the working-hook control.

Its no-path-leak evidence covers the **serialized public exception**. It does not prove erasure from Python exception context, native diagnostics or every logging path. Source inspection supports suppression of ordinary chained traceback display through `raise … from None`.

The cache-semantics correction is right: `resize` changes capacity and calls `shrink_to`; `clear` removes entries separately. Deserialization constructs a fresh Unigram cache, explaining why deleting only `_clear_cache()` was behaviorally equivalent for that fresh constructor. This is distinct from the new fail-closed hook-availability obligation. [Pinned cache source](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/tokenizers/src/utils/cache.rs), [deserialization](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/tokenizers/src/models/unigram/serialization.rs), [constructor](https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/tokenizers/src/models/unigram/model.rs).

Retained final-hash results show:

- Six unit tests passing, including 804 encoding comparisons over 201 texts.
- Q4-6 DB coverage complete with zero failed reads; zero standalone keys after offer and search, embedded counts `[0]` and `[0, 2]`.
- Four round-four mutants and three round-three reruns reaching their intended assertions.

No new B4 production regression is established. B4 changes tests only.

**Verdicts and closure**

| Item | Decision |
|---|---|
| A4 | **NO-PASS** — F-A16C8Q-01 |
| B4 | **PASS with recorded limits** — bounded scanner/evidence repair |
| F-A16C8T-01 | **Not closed**; truthful-negative refusal repaired, contradictory prose remains |
| F-A16C8T-02 | **Closed within the declared scanner scope**; universal native-retention qualification remains open |
| F-A16C8T-03 | **Closed** by the corrected report and verified dependency semantics |
| F-A16C8R-05 | **Not closed**, through F-A16C8Q-01 |

B4’s verdict does not close full Q4-6 qualification, CH-1/OQ29, previously unqualified CH-2 chains, or integration acceptance.

**What needs a run**

1. Revised A4 CLI-output tests for false claims through `oracle`, `limitations` and omitted observation, plus truthful negative/fail/gap/unobserved controls; corresponding mutants and affected regression.
2. A scanner tail-overlap control that restores the former ownership expression and demonstrates the double count.
3. The general mutant runner’s actual study-overlay path after its existing anchor blockers are resolved.
4. Socket-dependent W-28 and `RoundTwoMirror` cases, relevant skipped cases, and final assembled regression before integration acceptance.

The supplied targeted B4 runs need not be repeated merely to reproduce this review.

**Required disclosures**

**Material findings:** F-A16C8Q-01 is the material blocker. Additional coverage limits are stated above. No agents were launched, and no additional scientific finding was established.

**Realized results and null envelope:** Yes—this review examined retained test/mutant results and prepares review evidence. It covered the two pinned diffs, relevant producers/consumers, scanner and construction boundaries, reports, targeted tracebacks, source hashes, D4/evidence bindings and pinned upstream cache source. It did not execute workloads, establish native allocation liveness, qualify other processes or native libraries, measure performance, resolve heading semantics, or establish whole-suite/integration success. Materiality was judged by false protection claims, missed retained keys, incomplete-negative scans and publication/error-boundary failures. This captured response is the deliverable; repository persistence remains unresolved for the authorized integrator.

**Variants:** Yes—two baseline/candidate pairs were compared. The inspected retained results cover **16 distinct mutant definitions**: five A4 protection mutants, four study mutants, four B4 round-four mutants and three B4 round-three reruns. Subtests and controls are not additional independent variants. Selection favored reaching the actual semantic owner and failing at the intended assertion. Existing fixtures and the 201-text corpus were reused; no held-out evaluation was demonstrated. B4 reports one repair design and a ResourceWarning correction. Earlier search history is incomplete, so these counts describe this package, not the entire development campaign.

**Accepted D1/D2 tensions:** No consequential judgment here relies on accepted D1 scientific meaning or D2 numerical/evaluation rules. I inspected D-208, relevant D4/evidence clauses, the prior review and searched owner records for the later D4/evidence revisions. I did not perform a project-wide D1/D2 tension search or access an external issue tracker. D-208 itself records F-D207-R3-01 as awaiting a D2 revision; I did not adjudicate it or rely on the affected rule. This is not a claim that no D1/D2 tensions exist.

Historical memory informed identity/authority discipline only; current conclusions were checked against the supplied package.

