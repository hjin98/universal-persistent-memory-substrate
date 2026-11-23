# UPMS Slice 1a-core Increment 10a Review (Astra)

**Reviewer:** Astra, GPT-6, OpenAI family, through the Codex API harness.  
**Date:** 23 November 2026.  
**Governing protocol:** SSDP 7.2.1, explicitly assigned by workplan candidate 4.

This is **additional, same-family scrutiny**: Sol and I share the OpenAI family. It does not satisfy the outside-family review requirement.

**Decision: NO-PASS within increment 10a’s stated scope.** A Boolean-equivalent rewrite can suppress an insertion-only E2 match and produce an absence result. The reference matcher repeats the defect.

This review was read-only. I ran no tests, imported no UPMS application modules, changed no files and launched no agents. Counterexamples below are source-derived trajectories, not reproduced runtime results.

## 1. Package identity

All **41 supplied file hashes matched**, including at the final check. The source digest, recomputed using the runner’s path-and-content algorithm, matched:

```text
48a6315f63c6fd985538c680a5d20d9d10a1fb4f2065e515b0fc28cfce489ff8
```

The reviewed implementation is commit `623fa9e`, under review-request commit `a8c87ff`. I compared its changes with its parent.

### Supplied files

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
6a8902de734e4a43436caa7009538ba6ce83b8bf14f36e4fa85951df2bcf1a4d  workplans/active/UPMS_Owner_Questions_10_2026-11-23.md
209de512d760ca594e503a15862afe74560b5ac6b854acd92f416edba92ea274  .dev/runs/s10a/brief.md
c16df0733fe1a970fa5b5988cb9c15b0df559ced77112e8035cc02c7a8dc4683  .dev/runs/s10a/report.md
c634695e6b903425634b50e37531fcb4403a2d67300574bb25e4316fdfa763f5  src/upms/README.md
40bea02e405dac36736372d78e8a0da3b6eba1edd44c4bc486068e477575ff40  src/upms/rendering.py
b209c43ee5f9b855c89812e72429a88ce26a9a13dd1b8f928e4653eb9cc5666f  src/upms/eq.py
105491175031082bbb89ecd87726dee1723364646fc413d28163662b3ca261f6  src/upms/e2.py
821453374c666b8af2d44e26386e4600ee318b9a39cd59558cd1ef9773a04d82  src/upms/db/migrations/0009_rendering_e2.sql
d310c60dd95ef4b2b2ff49c907fa3d7016f01aad02261b8ef11201d59a522e1d  src/upms/capture.py
616aabc458d5237f10e016458ca1bc4290eaa3d91a80b58e52cbf7dab5667345  src/upms/daemon.py
cdc0596d3793e78518a026e1e5ba2348d6cdcc6336c5b55c32a8705c2d4d6599  src/upms/mcp.py
cf33fbccb7c2e44a2dd822219aaeda19c0695377fbe1ef8276cabebeae8c814c  src/upms/authz.py
338efa7a84cd1123402b9efe7b802c3bddf57fe8387b66e4ccea4596cbbc5a65  src/upms/reads.py
4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192  src/upms/analyzer.py
e81467c6ce17be8dbf6b5e73381aef9960cb49f0b257aec3210fe570ee0dbbcf  src/upms/lexical.py
8590c4ad7cf7fdad5f0c512d9d88c04a64721715ac5adc91267b05e1a42fe6e3  src/upms/index.py
527ad3ebc379eb734cffdf49da0215397425808092ce767443bc3ce8d860f5a7  src/upms/index_jobs.py
6b56bd6e8d1b4fcd65d106beeae0005c81a2cf4e5e1bccddd866a4de7225a8e5  src/upms/index_reference.py
097d4ddf8e7861730c475a6ed0c3fe061f5ac1e5bc14bcc274431a0a23cca8dc  src/upms/worker.py
ed51c49486b1eab7ec2c4cb973ea7a824bc6cf8374c4eee387bf09e5e63c53de  src/upms/cli.py
d01835ee708b3e505976c160ea8d15388f9c711dd63bdb2e9303952d5ac78e1c  src/upms/db/migrate.py
9dc3b5a908490d36898eb2ed04db990493a1e56b72b3ce0c0a70947e471cb399  src/upms/db/migrations/0008_lexical.sql
ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03  src/upms/db/migrations/0001_canonical.sql
8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee  src/upms/crypto.py
c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a  src/upms/keys.py
316a7578a2b555ce461a2602c7786c2ab9c76f39e148c52e51a6608e864c2dd0  src/upms/release.py
8b10eff738453eaaf8cd8ed53fcf4a4d1410ff5c1878028fe0e608015b83c026  src/upms/delivery.py
b5b7cce0bbbf5a0144266a0361852b18a5cf1326c3488cf698bfe3f02fd6e217  tests/test_index_e2.py
423c1ee23e748b76902b31f066900a37ab557673bdd0ba5e02f427b5f4abd166  tests/test_index.py
4287403edf73b997f17acb08938ba93bacd678fb00eb34530c2a76580e66b776  tests/test_skeleton.py
5d23be5d010042914ab66b681e7a8a94c6ca937bb6607c90d087087ef791bb42  tests/review_mutants.py
6a434ccebe99f3e092272ec27ac98389dc83067885375cb291b3552e016234a0  tests/README.md
85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3  tests/base.py
```

### Additional authority records checked

These records bind the accepted texts and approved workplan; frozen candidates’ old status headings do not override them.

```text
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f  workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
```

## 2. SERIOUS CHALLENGES and Sol’s questions

### SC-I10A-01 — E2 storage and provenance vocabulary require authoritative reconciliation

**Owner:** D4 §5.2 and §10.5, with D3 annex R7.3 implicated for insertion provenance. **Disposition:** sustain Sol’s second concern as a bounded contract gap.

The concrete mismatches are:

- D4 §5.2 makes the `segment` fields and constraints contractual, enumerates `E1` and `A`, and names analyzer or embedding version. Migration 9 and `IndexJobs.publish` add `E2` and extractor version.
- D4 §10.5 enumerates `original`, `extraction` and `rendering_insertion`. An indexed declaration returns `via: declaration` from `e2.py`.
- Annex R7.3 says matches through an insertion carry `via: rendering_insertion`. An inserted issue identifier returns `via: extraction`, alongside `representation: rendering`, interpretation labels and the original citation.

**Concrete trajectory:** store a declared index term, rebuild E2, and query it. The implementation’s normal result uses a `via` value outside D4 §10.5’s list. Likewise, querying an inserted `#654` uses extraction provenance where R7.3 specifies insertion provenance.

These outputs are intelligible and do not, by themselves, imply support. Nevertheless, the brief cannot amend accepted enumerations.

**Bounded resolution:** reconcile the storage representation and the distinction between extraction/declaration provenance and original/rendering representation in the owning specifications and evidence. An implementation may instead demonstrate an existing contract-conforming mapping. This review does not ratify the extensions or assert that E2 itself is unrealizable.

### Sol’s first concern — Processing records versus “invokes no processor”

**Not sustained as an implementation blocker merely because E2 has a processing record and manifest.**

D4 §9.2 explicitly requires those records for rule extraction. Their existence does not establish that a gated model or external service was invoked. Core §§8.4 and 11.1 describe model invocations; core §12.7 and D4 R-24 permit deterministic rebuilding under containment. The inspected E2 path performs local deterministic extraction without a model.

There is terminology debt in §9.2’s use of “processor,” which should be reconciled with R-24. The safe reading preserves both durable processing provenance and the prohibition on model invocation under containment. This disposition does **not** authorize a future model-backed extractor through the deterministic worker path.

### Earlier challenges

**SC-I9-01 / SC-I9C-01** and **SC-I9-02 / SC-I9C-02** remain open:

- Watermarks 100 and 200 place position 150 in the lowest-watermark delta but outside the newest-watermark delta.
- A burst of 10,001 spans, an extended KMS outage or an unbounded rebuild defeats the unconditional cadence bound.

Nothing inspected here closes those owner questions. They are not the new counterexample on which this NO-PASS rests.

## 3. Findings

### F-I10A-01 — High, blocking: Boolean negation loses rendering matches and can falsely report absence

**Locations:**

- `src/upms/e2.py:268–280`: structural formulas retain nested `not` nodes rather than lowering them to negation normal form.
- `src/upms/e2.py:305–308`: every `not` discards route facts.
- `src/upms/e2.py:322–325`: a satisfied rendering is omitted unless it retains facts.
- `src/upms/e2.py:245–251`: the resulting empty, fully evaluated result can report absence.
- `src/upms/index_reference.py:302–304, 338–342`: the reference matcher repeats the same loss.

**Authority:** D2 1.11 §3.1’s Boolean/NNF contract and §4’s exact routes; D1 1.22 Definition 16.2 and execution-completeness semantics.

**Concrete counterexample:**

1. Store original span `He fixed it yesterday.`.
2. Add a valid rendering inserting ` [Bob Lee #654]` after `He`.
3. Publish E2 covering both revisions, with usable keys and no pending spans.
4. Evaluate:

```python
p = Structural("issue", "#654")
q = Not(Not(p))
```

For `p`, the rendering has a recorded extraction and a route fact, so it is returned.

For `q`, the inner `not` computes false and discards its facts. The outer `not` computes true but also retains no facts. The final filter drops the rendering because it is a rendering without facts. The original does not contain `#654`, so it is false. All spans nevertheless have known truth values and the E2 parts are evaluated.

Consequently, the code yields an empty match set with `absence == True` for `q`, although `q` is Boolean-equivalent to `p`.

The reference matcher also drops the rendering. Production/reference agreement therefore cannot validate this behavior.

**Bounded repair:** normalize structural and mixed Boolean predicates consistently with D2 before evidence collection, and keep predicate satisfaction distinct from presentation deduplication. Preserve the positive extraction witness through double negation. Add independently specified checks for double negation and De Morgan equivalents over insertion-only matches, including their citations and absence status. Repair the reference implementation independently.

This belongs to 10a’s implemented Boolean evaluator. It is not the deferred cross-language query-tagging limit.

### F-I10A-02 — Medium, evidence blocker: two required earlier mutant definitions cannot mutate this tree

**Locations:**

- `tests/review_mutants.py:63–66`, `i3_07_existence_only`.
- `tests/review_mutants.py:112–115`, `i4_05_any_principals_session`.
- `tests/review_mutants.py:1461–1464`, invalid-anchor handling.

**Concrete counterexample:** static inspection found zero occurrences of each definition’s required anchor in its target:

- The first expects the former `authz.rights_on(...)` declaration check; `capture.py` now uses ID validation and `authz.readable(...)`.
- The second expects the former session-query string ending immediately after tenant equality; `authz.py` now continues that query with the restore-ended-session condition.

Selecting either definition on the bound tree necessarily produces **`invalid`**, before its intended test runs. Both target files changed in 10a, so the request’s literal “every earlier mutant on a file 10a changed” includes them.

**Bounded repair:** rebind these mutations to the current enforcing expressions, or explicitly reconcile their replacement coverage and the required selection. Publish the exact selected labels and rehash revised definitions. Neither silent exclusion nor a numerically matching total establishes the requested coverage.

I did not observe the running process’s actual label selection, and I do not claim these invalid outcomes have already been filed. At the final check, `tests/review_mutants_result_increment_10a.md` did not exist.

## 4. Conformance and evidence assessment

| Area | Source-review conclusion and limit |
|---|---|
| Rendering writes | The public parser permits insertion fields only; offsets are checked against UTF-8 boundaries. Source, links and context are authorized before construction and checked again at commit. Declarations, released-class union, marks and exposure use the shared capture path. |
| Encryption and acknowledgements | Rendering payload and edit metadata are sealed. E2 lookup values are keyed hashes inside encrypted bodies. The acknowledgement uses the existing size-only accounting path and contains no submitted text. |
| E1 representation | Separate keyed representation domains, insertion-range checks, original citations and copied-occurrence projection are present. These support the nominal T163 branch. |
| Retirement | Rendering/source/link retirement checks participate in population selection and replacement-body construction. CH-3’s test injects canonical barrier facts; it does not exercise the future lifecycle command or purge controller. |
| Extraction | All six families have recognition code, version and byte-range construction. The fixed fixture checks each family and non-ASCII offset displacement. This establishes neither universal spelling coverage nor extraction recall. |
| E2 availability | Readiness/key checks precede lookup; decryption and canonical failures have unavailable/unevaluated paths. Unprocessed spans remain unknown. F-I10A-01 defeats a separate Boolean-to-result boundary. |
| Publication | The attempt and manifest commit before the worker receives its descriptor and payload keys. Publication checks the barrier, prior set and current key, then publishes descriptors, readiness, retirements and completion transactionally. |
| Worker boundary | New direct SQL grants are narrow; declaration/rendering metadata arrives through the manifest-bound operation. The supplied S-1 fixture checks selected forbidden columns and writes, not every possible privilege path. |
| Regression | I inspected the shared capture, authorization, daemon, MCP, lexical/index, worker, read and CLI changes. I found no additional concrete regression beyond the findings above. This is not an independently executed regression result. |

### Oracle and mutants

The reference matcher has separate recognition, byte accounting and lexical matching code. That is useful independence from production helpers. It is **insufficient semantic independence at the Boolean rendering boundary**, as F-I10A-01 demonstrates.

All **43 `c10a_` definitions** have uniquely occurring anchors, and their intended test methods exist in `test_index_e2.py`. Their claims still require careful interpretation:

- `c10a_rendering_can_delete` tests rejection of extra deletion/replacement fields; its mutation merely permits those fields and does not implement byte deletion.
- `c10a_e2_wrong_key_looks_empty` removes the readiness key check, but authenticated-body decryption still rejects a wrong key. Its intended test discriminates the specific `index_key` unavailable classification; a kill alone does not show that this mutation permitted false absence.
- The runner counts an intended test’s `ERROR` as well as `FAIL`. A result therefore needs its failure examined before being interpreted as evidence for the named semantic claim.

The reported 461-test suite, 125-test Unix run and Sol’s offline checks are **reported development evidence**. I did not rerun them or verify their raw logs. The matching tree digest establishes candidate applicability, not successful execution.

## 5. Readings and split

| Reading | Disposition |
|---|---|
| **I-99** | Supported at source-review level: insertion-only author writes, commit-time dependency authorization, required declarations, protected metadata, exposure and accounted acknowledgement. |
| **I-100** | Supported for the inspected positive E1 rendering branch and its copied-occurrence suppression. It does not establish correctness of all mixed E1/E2 Boolean results. |
| **I-101** | Supported as the stated bounded recognizer. Its separator-bearing paths and other spelling rules are limits, not recall guarantees. Rendering E2 records only extractions touching insertions; copied identifiers are deliberately outside that rendering’s E2 extent. |
| **I-102** | Hashing, protected storage, canonical value confirmation and empty assessments are supported. The `via` vocabulary remains subject to SC-I10A-01. |
| **I-103** | **Not supported in full.** Unknown treatment for unprocessed E2 spans is present, but Boolean satisfaction and retained route facts disagree in F-I10A-01. The earlier watermark, cadence and cross-rule limits remain. |
| **I-104** | Manifest-before-input, union propagation and transactional publication are supported by the inspected paths. Runtime claims remain limited by unexecuted review checks and pending mutation evidence; the E2 catalog extension needs SC-I10A-01’s reconciliation. |

The **10a/10b split is reasonable within the approved workplan and D-147 delegation**. It permits reviewing model-independent branches without fabricating embedding evidence. Chunks, vectors, tier A, similarity branches and their qualification remain in 10b or subsequent increments. No case closes here.

The role correction is also properly disclosed: this review is additional OpenAI-family scrutiny; the Claude review supplies the requested outside-family perspective. This record does not decide the owner’s pending confirmation in questions 10, question 3.

## 6. Decision and reopening requirements

**NO-PASS for increment 10a within its stated scope.**

The decisive implementation counterexample is **F-I10A-01**. A green mutant run cannot overturn it, because the current oracle shares the error and the supplied fixtures do not exercise the equivalence.

Re-review needs:

1. A bounded repair of Boolean rendering results and independently specified regression evidence.
2. Reconciliation of the invalid earlier mutant definitions and an explicit selected-label record.
3. A disposition of SC-I10A-01 that preserves the distinction between implementation review and amendment of accepted authority.

Any later PASS remains conditional on the required mutants being killed by their intended tests on the reviewed tree. No implementation acceptance, case closure, deployment authority or closure of the earlier Serious Challenges follows from this review.

## 7. Findings, null envelope, variants and tension search

**Material findings:** F-I10A-01 and F-I10A-02; SC-I10A-01 requires authoritative reconciliation. I established no new empirical scientific result or defect in D2’s covering-summary proposition.

**Realized results and null envelope:** I reviewed reported development results and prepared review evidence. My own realized observations were file hashes, source-tree digest, Git differences and static AST/anchor checks. I produced no UPMS execution results.

The examined envelope covers the requested contracts, changed implementation paths, rendering provenance, exact matching, encryption, publication, worker boundaries and test/mutant definitions. Materially unexamined areas include live PostgreSQL behavior, socket execution, runtime races, failure timing, physical purge, model behavior, performance qualification and the pending mutant outcomes. Materiality was assessed against exact-result preservation, honest absence, confidentiality and the stated increment boundary.

**Variants:** I compared one candidate with its predecessor and inspected alternative predicates and fault definitions statically, including all 43 new mutants and the 152 definitions targeting changed files. I executed zero implementation, model or parameter variants and selected no implementation experimentally. Sol reports three successive implementation states using overlapping development inputs; I did not reconstruct or deduplicate the whole author/integrator search. No held-out qualification claim follows.

**Recorded-tension search:** I searched local active review records, archived workplans and `history/SEMANTIC_EVOLUTION.md` using current and predecessor D1/D2 references, F-43, Definitions 16.2/16.10, D2 §§3–4, extraction/rendering terms and the increment-9 finding identifiers. I inspected the relevant current ratifications, owner questions, README and increment-9 review dispositions.

| Record / content-claimed asserter | Binding and recorded status |
|---|---|
| Increment-9 Astra and Claude reviews; owner questions 10 recorded by Claude Opus 5.5 | Delta-definition and cadence challenges remain open against D2 §2, D4 §§2/9.3 and annex R6/R15. The questions propose amendments; they do not ratify them. |
| Claude’s increment-9 repair reviews, F-I9CR-01; Claude Opus 5.5 | Local tension with D2 1.11 §4.3/§4.5: cross-rule absence. Later recorded as closed **as a stated limit**, with implementation work retained for increment 11. Astra’s subsequent review also retains that limit. It is not a repaired runtime property. |
| D1 1.22 ratification; owner decision recorded by Claude | F-D122-01 remains editorial debt. The ratification does not qualify author-aware retrieval or establish execution correctness. |
| Prior increment-9 review’s tension inventory; Astra | Records predecessor summary-failure/containment repairs and D2 cost/unit closure entries, with F625-01 retained as editorial debt. I inspected this inventory but did not independently reconstruct every underlying historical disposition. |

Remote issue systems and private review channels were not searched. The local search was bounded rather than an exhaustive adjudication of every historical finding. No additional unraised D1/D2 authority contradiction was established within it. F-I10A-01 is a new implementation tension with coherent D2 semantics, not grounds to weaken those semantics.

This final message is the review record. Repository persistence remains with the integrator because the request prohibits file writes.

