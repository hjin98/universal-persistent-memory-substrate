# UPMS Increment 16c-8c and 16c-8d Fifth-Round Review (Astra)

**Reviewer:** Codex, GPT-6, OpenAI family, AI. Astra is the requested designation; this session does not expose an Astra-specific backend identifier.  
**Harness:** Codex API agent, read-only shell/Git inspection.  
**Date:** 6 December 2026. **Protocol:** SSDP 7.2.1.

**A5: PASS with recorded limits. B5: PASS with recorded limits.**

No new **SERIOUS CHALLENGE** or material **F-A16C8V-NN** finding is established. The existing SC-16C8C-01 expected failure remains outside this repair’s closure.

No files were written, created, renamed or deleted. No tests, mutants, probes or application workloads were executed. No agents were launched. This review is outside Claude’s model family; shared specifications, fixtures and builder-produced execution evidence remain common-mode limits.

**Identity and hashes**

`R = /home/samjin/agent-skills/universal-persistent-memory-substrate`.

All four supplied hashes match recomputation:

```text
09458eb14bea7f72c9dcd0a0ebb5f9c7394944d71efb958c5ddd0ab7f7afe17f  .dev/wt8c/.dev/wip/c8c/REPORT-r5.md
7a9459e38e0585bdc0a1487e6d9ca244eb3c7e11f8b0f17159bf4e28310e56ea  .dev/runs/c16c8c5/brief.md
5b9025d0c9cdd0696537aa9902e57a1f5c21f17627fa49baf825ea7e5b052f5f  .dev/runs/c16c8d5/brief.md
e597c7ead409c719eba3f3a19de773b7a80091295f87a2bc4c6199dce1f1a795  .dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Increment_16c8c_8d_Fourth_Round_Astra_Review.md
```

Both candidate worktrees were clean at the requested commits:

```text
A5 baseline   7d7cc510c6bfaa5c394a77cdc1791a1bd58f969f
A5 candidate  b251ca389ebf27d9e79e875ca19d4627a789a36f
B5 baseline   db74a62cb47253a28661cea92db2e7d92e7dd7fd
B5 candidate  0f008827f8ba44e1217f8fdf224ce3798012de2a
```

Recomputed changed-file hashes match those retained in the round-five logs:

```text
A5:
cb76e202b177e2b7948c2281f703bc12782ff5cc3adfecc3609447d241aea2ed  tools/study/records.py
fb1909c98d7ca3683e09be0e9b85b50cc86d1a338757fed65ea579fb797ddfc1  tools/study/__main__.py
97468574fb462bd00c04de30c7dfa192ea67837f51a9e9541ba5f2866308519f  tools/study/README.md
e1f20c1d17588565680ee1d4d24aebc0c108c17f1fe8403d7ca2c25484dfcdf7  tests/test_increment16c8c.py
3fd09f55896c7e6734567bd4febe852980eebaa15da8a2a77a0ac017cd0dea89  tests/test_increment16c8c_db.py
33b726b0c222f050af1d2cc2b407df383eef9646ea92c617d41b29cb8cd9aaee  tests/review_mutants.py

B5:
b867a26235eb31c2d9dc8612fc8c0d447e0c6dac8110593c6930dff3544d220e  tests/test_increment16c8d.py
924e27957386f9290739d3368f1985921b7a236475fae0e744478b16c76eae3f  tests/review_mutants.py
```

I also reverified D-208 and its operative D4/evidence bindings:

```text
ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0  UPMS_Owner_Ratification_D207_Package_2026-12-03.md
508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md
d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md
```

These files reside under `R/workplans/active/`. The relevant clauses are D4 §24 R-10 and evidence W-28, Q4-6 and §7. D-208 accepts no implementation.

**A5 assessment**

The previous counterexamples are repaired at the producer and documented reader boundaries.

At [records.py:128](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8c/tools/study/records.py:128), the protection producer generates the claim tuple independently of caller prose. For a genuine one-node observation, neither caller `oracle` nor caller `limitations` can change its generated negative claim. Subject/property arguments are refused by the function signature.

Omitted observation produces `kind: protection`, `result: gap` and `node_loss_durability: not_observed`, including when the supplied result was `pass`. Failed or gapped replica cases remain unclaimed.

The general producer retains its ordinary caller-defined evidence tuple, carries no protection fields and refuses a protection argument. [protection_claim](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8c/tools/study/records.py:179) validates the record and refuses the general kind. Consequently, arbitrary general prose does not qualify as W-28 evidence through the documented reader.

**Human-readable separation is adequate for this bounded contract.** Caller prose is nested under `caller_input`, with the explicit attribution:

> caller-supplied text, not validated and not part of this record's claim

The top-level oracle and limitations remain generated. The separation survives JSON serialization; it does not depend on recognizing dangerous phrases. A reader must preserve that nesting and attribution when presenting excerpts.

Two limits require precise interpretation:

- **Validation establishes internal consistency, not authenticity.** It rebuilds from inputs embedded in the same record. Changing `caller_input.oracle` alone can still validate; coherently replacing an observation and its derived fields can also validate. Thus “refuses an edited record” should be read as “refuses a record inconsistent with its embedded inputs.” It does not establish that status was genuinely observed, that the case ran, or that the record matches an independently retained original.
- **`require_current` remains a freshness/result check.** At [dependency_gate.py:113](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8c/tools/dependency_gate.py:113), it neither validates record consistency nor establishes W-28 eligibility. For example, changing a gap record’s `result` to `pass` can satisfy this function when its dependency/configuration bindings match. This is acceptable for the present bounded repair because it does not interpret protection claims, and the documented W-28 reader performs the kind/consistency check. Its successful return must not be used alone as W-28 admission.

Accordingly, I found no surviving false node-loss claim through the reviewed routes **with genuine observed inputs and the documented reader**. This is not authentication or physical node-loss qualification.

**Regression and mutation evidence**

The general path’s result/gap calculation is preserved in `_final`; its existing freshness consumer still receives the fields it uses. Searches of the tracked tools/tests and their call sites found no additional consumer interpreting general records as protection evidence. Study report tools do not consume these protection claims.

The retained A5 evidence shows:

| Evidence | Assessment |
|---|---|
| Nine targeted W-28 tests | Passed in retained log |
| Eleven protection mutants | Full tracebacks reach intended assertions |
| Seven study mutants; five distinct controls | Reported killed/passed |
| Affected regression | 144 tests, 512.618 seconds; one expected failure |

The eleven protection mutants discriminate caller-oracle and caller-limitation injection, unobserved-pass admission, general-kind admission, general protection fields, inconsistent edits, the earlier subject/property route, truthful-negative refusal, failed/gap claims and inconsistent protection states.

The seven study-mutant results have a narrower evidentiary limit: their runner distinguishes assertion failures from errors/skips, but suppresses detailed child output. Their retained report does **not** independently establish the exact failing assertion as the eleven protection tracebacks do. The three existing record-gate mutation anchors remain applicable after extraction into `_final`.

No general-path regression is established by this inspection and retained evidence. Whole-suite and general-runner qualification remain unclaimed.

**B5 assessment**

The new control discriminates the former expression.

At [test_increment16c8d.py:231](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt8d/tests/test_increment16c8d.py:231):

```text
block                   4096
key length                16
longest key               24
supplied scan-range end 4116
planted key start       4098

4096 < 4116 < 4120
```

The first read reaches the supplied range’s end and contains the planted key in its lookahead. Under the current `owned` bound, that start belongs only to the second block. Restoring the former expression grants it to both blocks.

The retained mutant traceback fails at the exact count assertion:

```text
actual:   [(2, 0), (0, 0)]
expected: [(1, 0), (0, 0)]
```

The control also requires complete accounting: `(expected, scanned, failures) == (4116, 4116, [])`.

Precisely, this is a shortened supplied scan range within a larger anonymous mapping. That exercises the relevant `high`/lookahead branch correctly; it is not a separate demonstration of kernel mapping enumeration.

The retained B5 logs show seven module tests passing and all five selected mutants—the new tail mutant plus four round-four reruns—failing at their intended assertions. B5 changes tests only.

The earlier scanner limits persist: preceding-byte classification does not establish allocation ownership or liveness; scanning is not an atomic process snapshot; embedded occurrences remain unresolved. The new control closes the dedicated tail-regression gap, not universal native-retention qualification.

**Verdicts and closure**

| Item | Decision |
|---|---|
| A5 | **PASS with recorded limits** |
| B5 | **PASS with recorded limits** |
| F-A16C8Q-01 | **Closed** for the documented W-28 producer/reader |
| F-A16C8T-01 | **Closed**: contradictory claim prose separated; truthful negatives retained |
| F-A16C8R-05 | **Closed**: real one-node status feeds the actual producer, with emitted-record assertions and discriminating mutants |
| Fourth-round tail-control limit | **Closed** by the new placement and intended mutant failure |

These decisions do not establish integration acceptance, full Q4-6 qualification, physical replica durability, or closure of unrelated prior findings.

**What needs a run**

No repetition of the already bound targeted runs is required merely to reproduce this static review. Remaining execution obligations are:

1. The general review-mutant runner’s actual study-overlay path after its existing anchor blockers are resolved.
2. Socket-dependent BK6/BK7 W-28 and relevant `RoundTwoMirror` cases omitted from this package.
3. Final assembled regression before integration acceptance.
4. If exact-assertion qualification is claimed for all seven study mutants, retain their detailed failure traces; the present summary cannot supply them.

**Required disclosures**

**Material findings:** No new material finding was established. The input-authenticity, freshness-consumer and evidence-coverage limits above are material qualifications. No agents were launched and no additional scientific finding was established.

**Realized results and null envelope:** Yes—I reviewed retained test/mutant results and prepared review evidence. Examination covered both pinned diffs, producer/reader and consumer boundaries, relevant prior findings, authority bindings, changed-file hashes, targeted tracebacks and regression summaries. It did not execute software, authenticate original observations, exercise actual node loss, establish native allocation liveness, resolve SC-16C8C-01, or establish whole-suite/integration success. Materiality was judged by false protection claims, erroneous evidence admission and incorrect scanner counts. This captured response is the deliverable; repository recording belongs to the authorized integrator.

**Variants:** Yes—two baseline/candidate pairs were compared. Retained results examined cover **23 distinct mutant definitions**: eleven A5 protection mutants, seven study mutants and five B5 mutants. Controls, subtests and repeated executions are not additional definitions. Selection followed the requested repairs and affected regression surfaces, with intended-assertion discrimination where traces were retained. Existing fixtures and B5’s 201-text corpus were reused; no held-out evaluation was demonstrated. Earlier development/search history is incomplete, so these counts describe this review package, not the entire campaign.

**Accepted D1/D2 tensions:** No consequential judgment here relies on accepted D1 scientific meaning or D2 numerical/evaluation rules. I inspected D-208, the relevant D4/evidence clauses and prior review records, and searched owner records for later D4/evidence ratifications. I did not conduct a project-wide D1/D2 tension search or access an external issue tracker. D-208 records F-D207-R3-01 as awaiting a D2 revision; I neither adjudicated nor relied on that rule. This is not a claim that no D1/D2 tensions exist.

Historical memory informed review-format discipline only; current technical conclusions were checked against the supplied package.

