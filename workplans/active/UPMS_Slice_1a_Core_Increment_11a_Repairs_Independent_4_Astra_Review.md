# UPMS Slice 1a-core Increment 11a and D-186 Package Review, Independent Round Four (Astra)

28 November 2026 · Independent review · Read-only

**Reviewer:** Astra, the requested review designation; OpenAI GPT-6-family Codex, outside the Claude family. The exact serving-model identifier is not independently exposed by this harness. No sub-agents participated.

**Harness:** Codex tool harness, shell inspection, Git, Python, temporary PostgreSQL databases over Unix sockets, and temporary mutated source copies. Governing protocol: **SSDP 7.2.1**, also declared by implementation workplan candidate 4.

**Bound subject:** increment `8ea750754fef5255137b5dab833059265555cb36`, against `8a5377387cadfdc868881a8f26988b92c3c23b5f`, in `.dev/wt11a`. The candidate package and predecessors are bound in the manifest below.

**Independence limits:** this was not blind review. I read the author's reviews, tests and proposed repairs. Different model family does not eliminate shared assumptions, fixture limitations or anchoring.

| Recommendation | Decision |
|---|---|
| **A — Package: core 6.30, D2 1.13, D4 0.53, evidence 1.55, fit to put to the owner for ratification** | **NO-PASS** |
| **B — Increment 11a at `8ea7507`, within its stated scope under that package** | **NO-PASS** |

The main blockers are the contradictory candidate-window contract, recovery that silently changes the task allowance context, and incomplete recovery/evidence dispositions. The original similarity-state repairs withstand the checks performed here.

## 1. SERIOUS CHALLENGE

### SC-I11AR4-01 — High — The new window definition excludes the implementation’s oversized-group behavior

**Owner:** D4 specification, with the D3/D2 concretization boundary retained.

**Locations:**

- D4 0.53 §10.3 step 9, line 420.
- Evidence 1.55, C-10.3-16.
- `src/upms/search.py`, lines 1126–1154.
- `src/upms/README.md`, I-207, oversized-group limit.

**Contradiction.** D4 defines a window as releasing at most the candidate cap and being cut **only at a key group’s end**. A group contains a source and its renderings. Neither that definition nor the cited contract establishes a maximum group cardinality below the candidate cap.

The implementation explicitly does something else when the first group alone exceeds the cap:

```python
inside = cut == 0
ordered_keys = ordered_keys[:cut or CANDIDATE_CAP]
...
elif inside:
    out.next_cursor = last
```

I-207 acknowledges this exception, including its consequence: later renderings can be evaluated without their source. D-190 accepts the I-207 readings in direction, but the new normative definition does not carry this exception.

**Concrete counterexample.** In an independent disposable-database probe:

1. Create a source and its rendering.
2. Search for both revision identifiers.
3. Set `CANDIDATE_CAP = 1` and generate them in one block.
4. Observe one candidate released and the continuation cursor placed **inside their shared group**.

The native execution produced:

```text
source key       = (6, source, source)
released         = [source]
candidate capped = true
next_cursor      = (6, source, source)
```

This is a scaled boundary witness, not a claim that I ran a 201-candidate group at the production default. At cap 200, the same conflict arises for a group containing 201 matching candidates.

**Why material.** The specification promises group-preserving windows while the implementation permits a cut that changes which source context accompanies a rendering. C-10.3-16 marks the whole definition covered, although Q3-3 and Q3-4 do not discriminate this exception.

**Bounded repair.** Reconcile the D4 definition with the intended oversized-group policy. If retaining I-207’s exception under D-190, state the exception, continuation position and rendering/source consequences explicitly, and add a cap-plus-one same-group trajectory. If instead requiring group-preserving cuts, define how an oversized group terminates or progresses without exceeding the cap. Do not silently choose that different policy in implementation.

**Disposition:** unresolved; blocks package recommendation A and conformance recommendation B.

## 2. Other findings

### F-I11AR4-01 — High — Following an offered recovery switches a named task to the default allowance

**Owner:** D4 recovery and release accounting.

**Locations:** `search.py::_recovery`, especially construction of `args`; terminal re-issue construction in `_content`; `delivery.py::allowance`; D4 §§10.1, 10.6 and 10.10; D2 §10.7.

**Observed trajectory, using the pinned tokenizer and real release rows:**

1. Start a search under an explicit `task_ref`, with that task’s initial allowance set to 1,000.
2. Set `max_content: 1`, with one matching item.
3. The one-item page needs approximately `C_ref = 16`, `G_ref = 1,920`.
4. Recovery offers:

```json
{
  "tool": "upms_search",
  "args": {"plan_ref": "<plan>", "page_size": 1},
  "estimated_content_ref": 16,
  "estimated_structure_ref": 1920
}
```

5. Follow exactly those arguments.
6. The follow-up uses the default task allowance of 50,000 and releases the item.

The two release records had different task keys:

```text
original: task-key-v1:<digest>
follow-up: default
```

The follow-up released `C_ref = 16`, `G_ref = 1,931`; its envelope reported the default allowance.

**Interpretation.** This does not establish an adversarial authorization bypass: callers can explicitly choose delivery context. It establishes that UPMS’s own recovery silently changes the context supplied by the caller. The apparent recovery succeeds by charging another task.

There is also a simultaneous-bound defect: `_recovery` can choose the `max_content` or class-limit branch without establishing that the page fits the remaining allowance. Preserving the original task would expose that the proposed call still cannot obtain the item.

**Bounded repair.** Preserve the explicit task context in generated re-issues, or bind it through a specified recovery mechanism. Evaluate the relevant bounds together before promising a successful recovery. Add tests for:

- a named task whose allowance is insufficient;
- simultaneous `max_content` and allowance failure;
- class escalation with insufficient remaining allowance;
- terminal re-issue under a named task.

Assert both the returned result and the release records’ task attribution.

**Disposition:** blocks B. It also requires the package’s recovery semantics and evidence to say how task context is preserved.

### F-I11AR4-02 — Medium — P52-5’s executable owner-recovery issue remains unresolved

**Owner:** D4 recovery contract and evidence.

**Locations:** D4 §10.10; §10.6; evidence Q3-2 and C-10.10-15; `search.py::_recovery`; `test_D186R_1_a_page_only_the_task_allowance_keeps_out_is_the_owners_escalation`.

The allowance-only branch returns:

```json
{
  "call": "escalate",
  "by": "owner_direct_entry",
  "estimated_content_ref": "<C>",
  "estimated_structure_ref": "<G>"
}
```

It supplies neither the `approval_ref` described by §10.6 nor an executable owner command. The test verifies this dictionary; it does not obtain an approval, change the applicable allowance and follow through to release.

Nevertheless, §10.10 calls the next call executable, and Q3-2 says that **following each** recovery returns the item with `reissue_of` recorded.

**Concrete counterexample.** Take the allowance-only trajectory already present in the test. The returned object cannot be passed as the specified `upms_search` re-issue or as `upms approve <approval_ref>`: the required reference and transition are absent.

**Bounded repair.** Define the approval reference, owner action, task-budget effect and subsequent re-issue, then exercise that path. If this belongs to 11b, explicitly identify the 11a result as a non-executable escalation notice and mark the corresponding realized evidence incomplete. That narrower scope must not be presented as successful execution of Q3-2.

**Disposition:** P52-5 remains partially open. This is not a demand to implement all of 11b inside 11a.

### F-I11AR4-03 — Medium — Evidence 1.55 still overstates discrimination of new clauses

**Owner:** D4 evidence specification.

**Locations:** Q3-1, Q3-2, C-10.10-15, C-10.3-16, and the R-27-related coverage.

Three concrete gaps remain:

1. **No class can fit.** C-10.10-15 is marked covered, including “none when no class does.” Q3-2 has no trajectory exceeding every class’s structure/content capacity. A mutant that offers the largest class instead of returning no call in this branch is not distinguished by the stated trajectories.

2. **Oversized group.** C-10.3-16 claims the window definition is covered without the counterexample in SC-I11AR4-01.

3. **Remaining P52-11 clauses.** The new `key_unavailable` clause and Q3-6 repair an important omission. The evidence still does not separately bind the 5 ms inference-start rule, the “tokens counted only for inference that started” rule, and the first-cursor shrunk-window proposal exception to discriminating trajectories and rows.

There is also an oracle problem in Q3-1: after removing excerpts, it forbids any 12-character substring of a released record’s body in the remaining structure. A legitimate query echo can violate that oracle. For example, a record and its query can both contain `persistent-marker`; the plan’s query text remains after excerpts are removed. This is not an extra memory-derived copy.

**Bounded repair.** Add the missing trajectories and targeted mutants, or mark their rows partial. Make Q3-1 distinguish memory-derived text from legitimate query/plan fields—for example through query-disjoint planted markers and explicit projection checks. Do not substitute a broad substring prohibition for provenance-sensitive checking.

**Disposition:** blocks a claim that evidence 1.55 discriminates every new clause.

### F-I11AR4-04 — Low — Search-envelope metadata is inconsistent on two paths

**Owner:** D4 delivery.

**Locations:** `delivery.py::_fields`, particularly line 253; refusal delivery; D4 §10.10.

Independent pinned-tokenizer probes reproduced both cases:

| Case | Observed |
|---|---|
| Empty search with a returned result | `C_ref = 0`, `G_ref = 1,363`, but `content_parts = []`, although JSON and rendering were returned |
| New search without `query_text` | Refused correctly, with the scope note, but without `sizes.structure_ref` or `bounds.structure_limit` |

The first follows from using `c_ref` to decide whether result parts exist. After D-186, zero memory text no longer implies zero returned structure.

The second contradicts §10.10’s explicit “every `search` envelope” requirement.

**Bounded repair.** Derive `content_parts` from actual outbound parts. Carry the search structure metadata through refusal construction, with a defined bound where parsing failed. Add pinned-tokenizer checks for both paths.

**Disposition:** nonblocking by itself; D186R-4 is not completely closed.

### F-I11AR4-05 — Low — Two verbatim change maps do not replay byte for byte

**Owner:** package custody/change maps.

Every replacement anchor was unique. Five maps replayed exactly; two did not:

| Transition | Edits | Exact replay |
|---|---:|---|
| Core 6.29 → 6.30 | 10 | Yes |
| D2 1.11 → 1.12 | 12 | Yes |
| D2 1.12 → 1.13 | 12 | Yes |
| D4 0.51 → 0.52 | 17 | Yes |
| D4 0.52 → 0.53 | 28 | **No** |
| Evidence 1.53 → 1.54 | 22 | Yes |
| Evidence 1.54 → 1.55 | 24 | **No** |

The D4 replay retains an extra blank line immediately before R-34. The evidence replay retains an extra blank line immediately before Q3-6.

```text
D4 replay SHA-256:
3f96ef40b08e71598344c863c3ff7935300422f88c424dbba0b0715e78802a04

Evidence replay SHA-256:
2582fcece8571d12076c3a054f3b9935f1f2d09e434013bd29417716756f78d8
```

**Bounded repair.** Publish corrected change maps as new frozen artifacts, explicitly accounting for those deletions. Do not edit the reviewed maps in place.

These are documentary replay defects, not substantive semantic differences.

## 3. Dispositions of earlier findings

### Independent round three and owner-ruled findings

| Finding | Disposition |
|---|---|
| **F-I11AR3-01 — Later-window similarity state** | **Repaired for the examined trajectories.** Tests cover unbuilt, partly read, failed/missing segments, evaluated zero-proposal results, served proposals and subsequent pages. Relevant mutations were killed. |
| **F-I11AR3-02 — Changed similarity projection accepted on replay** | **Repaired for the examined projections.** The fingerprint binds similarity state and matches; the recomputed-vector failure and changed-match tests pass and their mutants are killed. This is not proof against every possible projection mutation. |
| **F-I11AR2-03 / SC-R10-A — Orientation and recovery** | The original whole-result-as-content obstacle is repaired under the candidate split. A pinned-tokenizer orientation search returned its item. **Recovery as a whole is not closed**, owing to F-I11AR4-01 and -02. D-186 disposes of direction, not implementation acceptance. |
| **F-I11AR2-05 — Terminal window** | D-187 supplies the previously missing owner direction. The implementation passes the examined terminal/re-issue cases, including an independent one-group evaluation-stop probe. This accepts a stated limit, not an eventual-completeness guarantee. |

### Claude round sixteen and addendum

R16-1, the tested portions of R16-2, and R16A-1 withstand the regression and mutation checks. R16-3’s conservative “unevaluated after an unserved budget-cut proposal window” behavior is now stated. R16-4’s normalization repair is present; the previously disclosed lack of a reachable out-of-set reason fixture remains a coverage limit. The multi-mark token-verifier limitation is not independently closed here.

### Claude package review

| Finding | Disposition against the new package |
|---|---|
| **SC-P52-01** | **Repaired structurally.** Core 6.30 now owns the third response part. The `C + G` task charge is expressly a proposal requiring ratification. |
| **P52-1** | Page cutting by the new bounds is stated. No new defect found in the examined ordinary page-cut mechanism. |
| **P52-2** | Substantially repaired by explicit `C`, `G` and whole-page checks. CM-1 and C-10.10-2 retain older two-part wording; refusal metadata remains defective under F-I11AR4-04. |
| **P52-3** | Terms are defined, but the new group-end definition creates SC-I11AR4-01. |
| **P52-4** | Terminal behavior now names what was kept/trimmed and distinguishes it from ordinary candidate-cap continuation. |
| **P52-5** | **Partially open.** Numeric-zero and `max_content` overlap repaired; executable owner recovery remains unresolved. |
| **P52-6** | Snapshot, session lifetime, allowed arguments, missing-query error and re-release cost are stated. Generated recovery’s task-context behavior remains defective. |
| **P52-7** | Substantive `G` treatment added to assembly cuts, `k*` and accounting. §14’s handoff still lists only `C_ref` and `E_ref`; reconcile that residual summary. |
| **P52-8** | D-188’s inclusion of inference and per-build cap is now stated in D2. |
| **P52-9** | **Partially open.** Several trajectories were added; the no-class-fits branch remains undiscriminated. |
| **P52-10** | The impossible oversized-single-excerpt case and subtraction-based `G_ref` accounting were corrected. The new substring oracle needs the qualification in F-I11AR4-03. |
| **P52-11** | **Partially open.** `key_unavailable` gained a clause and Q3-6; the remaining clauses listed above lack adequate separate coverage. |
| **P52-12** | Stated limits are substantially clearer, including other-operation orientation overflow and replay instability. They remain limits, not qualifications. |
| **P52-13** | Major citation and acceptance-route issues repaired. Residual older summaries, including D2 §14 and evidence CM-1, should be reconciled. |

### Claude D-186/D-187 implementation review

| Finding | Disposition |
|---|---|
| **SC-D186R-A — Scope growth** | The fixed-bound defect is repaired by the per-scope term. Independent pinned measurements support six constructed scope counts; full multi-scope database qualification remains absent. |
| **D186R-1** | The isolated whole-allowance check and escalation selection are tested. Combined-bound and executable-follow-through gaps remain. |
| **D186R-2** | Both estimated components are now supplied. |
| **D186R-3** | The meaning of `max_content` and the discontinuity at zero are stated. |
| **D186R-4** | Budget-only envelopes repaired; refusal envelopes remain under F-I11AR4-04. |
| **D186R-5** | The conflicting I-212 description was repaired. |
| **D186R-6** | The schema-version change in `c_ref` meaning is stated. Historical rows remain a measurement interpretation limit. |
| **D187R-1** | Fixed-work stop with nothing ordered is terminal and offers the appropriate re-issue. Tested and mutation-sensitive. |
| **D187R-2** | Independently exercised one-group evaluation-stop behavior in all four classes. This adds evidence, but does not cover the full multi-item/multi-page version of that route. |
| **D187R-3** | Re-issue page-size behavior is retained and tested. |

## 4. Assessment of the authority package

### Owner decisions

D-186 to D-190 are direction records, not hash ratification or implementation acceptance.

The package correctly distinguishes the proposed `C + G` task charge from D-186. **I support that charge in principle:** otherwise separating structure from memory text would remove a substantial part of returned context from the task allowance. Keeping `E` outside that allowance while including it in measured `X` is consistent with the explicitly limited guarantee.

The per-scope structure term is also a reasonable proposed realization. The measurements below support its intended scaling for the tested shapes; they do not establish sufficiency for every coverage projection.

D-188’s cap is per build and includes query inference. The documents now disclose repeated builds and the absence of a per-request hard-cap claim. D-189’s conditional merge permission is not evidence of convergence; this review performs no merge.

### Core, annex and D1

The third-part amendment resolves the direct two-part conflict in core §10.4.2. The scope statement in the envelope addresses the envelope-only consequence of D1 F-46.2.

The accounting can be read coherently with annex 6.28 R9: `G` is another constraint on returned context, while the task’s returned-context allowance charges `C + G`. The envelope remains additional and measured.

I found no new substantive D1 defect in that accounting change. This does **not** close Owner Questions 16, including the shared-index interpretation of core §7.4 against F-46. Nor does it establish that terminal windows provide exhaustive search.

### D2 1.13

The important distinctions now exist:

- §7.2 estimates `C`; it does not claim to predict `G`.
- §7.3 measures `G` during assembly and gives it its own bound.
- §7.4 cuts pages when either returned component fails its limit.
- §10.1 includes the structure limit in jointly reachable `k*`.
- §10.7 includes `C_ref + G_ref + E_ref` in released-context cost.

These rules are coherent as a proposed method. Admission is consequently not a guarantee that the assembled structure will fit; the runtime cut supplies that boundary.

The implementation’s silent task switch prevents relying on its generated recovery chain as faithful task-level realization of this accounting. Qualification, calibration and `k*` evaluation were not performed in this review.

## 5. Independent execution and evidential limits

### Regression and mutation runs

The independently rerun modules were:

```text
tests.test_increment11a
tests.test_increment11a_db
tests.test_skeleton
tests.test_release
tests.test_migrate
```

**Result: 156 tests passed in 222.139 seconds.**

Environment:

```text
Python       3.12.16
PostgreSQL   16.15
tiktoken     0.14.0
transport    Unix sockets
bytecode     disabled
```

The model directory and pinned tokenizer were bound. Most inherited regression tests nevertheless use their fixture sizer; binding the tokenizer does not turn those assertions into pinned-tokenizer measurements.

**Mutation result: 28/28 selected mutants killed by intended tests.** Selection comprised the 17 labels in the D-186c result record plus the round-three/round-sixteen/addendum repair labels. Mutations ran only in temporary source copies.

An initial review-runner regular expression misclassified the test failures. I corrected that review harness and reran the selection. The reported 28/28 result is the corrected run; the duplicate executions are not additional independent variants.

The source digest before and after these runs was:

```text
2db4118155cc5f7d05078e912e9498cc9ba4096e186d58e6fb99fe737b6e45bf
```

I inspected the supplied author logs, including the 977-test result. **I did not independently rerun the entire 977-test suite**, and do not rely on it as independent closure.

### Additional probes

Five independent database test methods passed their observational assertions:

1. Named-task recovery counterexample.
2. Refused-search envelope metadata.
3. Pinned orientation and empty-result envelopes.
4. Oversized-group cut.
5. One-group terminal stop across all four classes.

“Passed” here includes probes asserting the presence of a defect.

The one-group terminal probe advanced the controlled clock after entering the native evaluator. Orientation offered recall; recall offered explanation; explanation and decision basis offered none. Following the first two offers returned the source. This tests control flow, not real-load timing reliability.

### Pinned sizes and scope growth

Reference tokenizer:

```text
o200k_base/tiktoken-0.14.0/
446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d
```

A real one-item orientation result containing escaped and non-ASCII text measured:

```text
C_ref = 30
G_ref = 1925
E_ref = 136
```

A separate production `_content` probe used fully populated watermark fields, two matching candidates, a one-item page and a continuation:

| Readable scopes | `G_ref` | Structure limit | `E_ref` |
|---:|---:|---:|---:|
| 1 | 2,356 | 2,500 | 145 |
| 2 | 2,907 | 3,100 | 145 |
| 5 | 4,526 | 4,900 | 145 |
| 10 | 7,193 | 7,900 | 145 |
| 20 | 12,575 | 13,900 | 145 |
| 40 | 23,259 | 25,900 | 145 |

`C_ref` was 4 in each case. The envelope omitted the continuation next-call entry to stay within its bound; the result retained its continuation.

These are synthetic response-assembly measurements, **not** multi-scope database qualification or a proof for all coverage shapes.

### Bounds, migration and confidentiality

The examined assembly and delivery checks both enforce memory, structure and combined allowance bounds. The selected mutation tests distinguish removing those checks and omitting `g_ref` from accounting. The newly found failure is in recovery/context selection, not evidence that the ordinary release gate releases over its selected task’s bound.

Fresh migration and release tests passed. The version-23 default of zero for historical `g_ref` is consistent with earlier rows having charged the whole result through `c_ref`. I did not independently construct a historical production database and qualify every upgrade/reporting path.

The rerun search tests include hidden-record ranking and stopped-population cases. I found no new confidentiality counterexample in those paths. This is not a constant-time claim, a full multi-scope authorization proof, or disposition of the outstanding shared-index owner question.

## 6. Recorded tensions against relied-on D1/D2 authority

I searched the local active/archive workplans and semantic history using the accepted revision names, relevant clauses and recorded identifiers, including `F-46`, D2 §§2, 6, 7 and 10, `SC-I11A-01` through `-03`, `SC-R10-A/B` and `SC-P52-01`. I followed the relevant records listed in the manifest.

I also queried all visible GitHub issues for this repository. The successful query returned an empty list. That establishes no visible issue records through that query, not that private or external discussions do not exist.

| Record and binding | Recorded asserter/status | Treatment here |
|---|---|---|
| Owner Questions 16 §8, SC-I11A-01; D2 §6, core §10.2, D4 §10.3 | Claude’s record attributes the challenge to Astra; owner question remains open | Baseline ordering is not qualified by this review. |
| Owner Questions 16 §8, SC-I11A-02; D4 §10.4 and absence semantics | Same attribution; stronger implementation reading recorded, quantifier/A-delta question open | Conservative behavior is not owner disposition. |
| Owner Questions 16 §8, SC-I11A-03; D4 valid-time interface | Same attribution; refusal implemented, owner question open | No valid-time capability is inferred. |
| Owner Questions 16 §11; core §7.4, D1 F-46.2, annex T148/R5 | Claude records competing readings and requests a D3 decision | Shared-index interpretation remains unresolved. |
| SC-R10-A/B, Owner Questions 17/18 and D-186/D-188 | Owner direction recorded by Claude; supplied by the user as the operative decision record | Disposed in direction; realization reviewed here, not automatically accepted. |
| SC-P52-01 and P52 findings | Claude, author-family review | Treated as recorded evidence, independently checked where relied upon. |
| Semantic history concerning D2 1.11 accounting and D1 1.22’s stricter concretizations | Historical explanatory record | Used for predecessor discovery, not current authority. |

The search was targeted, not an exhaustive reconstruction of every historical review. No unavailable external correspondence was treated as “no tension.” Prior memory supplied review-process guidance only; old findings were not imported as current facts.

## 7. Required disclosures and decision boundary

**Material findings:** SC-I11AR4-01 and F-I11AR4-01 through -05. The principal material effects are contradictory window semantics, incorrect task attribution through generated recovery, and overstated evidence closure.

**Realized results and null envelope:** yes, I produced, ran and reviewed diagnostic results. The examination covered package replay, selected semantic consistency, release/recovery behavior, selected confidentiality regressions, envelope sizing, migration tests and targeted mutation sensitivity.

Materially unexamined areas include:

- full-suite independent rerun;
- production timing and terminal-window frequency;
- complete multi-scope database behavior;
- retrieval-quality, answerability and calibration studies;
- held-out or real-user performance;
- complete historical upgrade/reporting qualification;
- all possible coverage, error and reconstruction projections.

Materiality was judged by whether a defect can alter released results, task accounting, interpretation of completeness, or the owner’s acceptance decision. No null result is claimed for the whole system.

**Variants:** more than one variant was evaluated. The local executed set contains the unmodified tip and 28 distinct deliberate source mutants, with duplicate execution after a review-harness correction. Additional fixture variants included six scope counts, four terminal consequence classes and the counterexample trajectories above. Selection was adversarial and informed by prior findings; no held-out dataset was used. Earlier author trial history was not reconstructed, so this count is a local lower bound, not the project’s total selection history.

**Retention and persistence:** no reviewed source, candidate or review record was edited. Temporary databases and mutant copies were disposable. Commands, outcomes and this decision record are retained in the conversation; no repository review file was created under the read-only request. The proposed custodian is the owner or authorized review-package maintainer, with a new immutable round-four review file as the destination. Repository persistence remains outstanding.

**Revisit conditions:** publish corrected frozen package artifacts, resolve SC-I11AR4-01, preserve task context through recovery, explicitly dispose of the owner-escalation limitation, and add or accurately downgrade the missing evidence. Re-review the resulting hashes and implementation delta.

**A remains NO-PASS. B remains NO-PASS.** These recommendations neither ratify authority nor accept implementation, authorize publication, or establish convergence for D-189.

## 8. SHA-256 manifest

Paths below are relative to the repository unless otherwise stated. Large authorities were inspected selectively at the relevant clauses, with full-byte reads for hashing and change-map replay; inclusion does not claim line-by-line review of unrelated sections. Automatically imported dependencies are not individually audited.

### Authority, candidates, maps and review records

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a  history/SEMANTIC_EVOLUTION.md
```

The following files are under `workplans/active/`:

```text
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  UPMS_Architecture_Manual_Review_Candidate_6_29.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7  UPMS_Architecture_Manual_Review_Candidate_6_30.md
541ed5477aa641af302b09b3919b7e57a7b5bbeadf8c9e39105bc136b7926848  UPMS_Architecture_Manual_Candidate_6_30_Change_History.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  UPMS_Retrieval_Method_D2_Candidate_1_11.md
43d9d6ef548e6e67978b65190576cb0c8999dafcad126f5e6087c8e1bff625f6  UPMS_Retrieval_Method_D2_Candidate_1_12.md
13b202a60b9f26b0aa4175f8d632b81a6177c7a65e55839622308b67ce073f57  UPMS_Retrieval_Method_D2_Candidate_1_12_Change_History.md
bb6487c66c80180f3627b9a17d864dab3cff854571aced0b39604c0af2be766a  UPMS_Retrieval_Method_D2_Candidate_1_13.md
9276b53727d57d7e1fab46b7b4fac3c3508987b24a68aebdd3c12807738c8ecd  UPMS_Retrieval_Method_D2_Candidate_1_13_Change_History.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
36424df9b0cf9a4d1ceafd54b582bd988cc435089adda03b0366bda878309948  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52.md
4c0da1fa3c0d436b83b3684147aa73776145fb6d5114ffb56642eefad0b846d6  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52_Change_History.md
db1e2829fe70044c13ed61ca3c5ebe72c009c3481d36a893091bdff562a50d90  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53.md
34dfd57bfd499a58d6d79c208e4ebcbbe6376475deb462358da7ac9b0ba5dd61  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
a122cfa20d8e05e6d16e571288a1541bb30dcbc9c711dadb06e8c647b64fde55  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54.md
502ed5e883c06a8c630ce2849a098369cdffcca82cd032244da969939c2cc780  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54_Change_History.md
291af3e94eec8a764ad8358888e81d8bfb92fc97eea1ca9ecfdabfd65729584a  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55.md
534944b0e1419032e470b7d5cfe9c35788cff089b9183d1e9a444f777d6c00d4  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History.md
a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c  UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md
33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160  UPMS_Owner_Questions_16_2026-11-27.md
4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809  UPMS_Owner_Questions_17_2026-11-28.md
0ebd1a6025401b1a8d991020e7ee2365a2e1fd20d916a8ba4c1e338d444d4922  UPMS_Owner_Questions_18_2026-11-28.md
ced325b6158cad8cc2d284d2bb70c512d50b1c3a21cb1841802a1afb73431ee5  UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_3_Astra_Review.md
cfaebc173ad6203c6eb379703cab8664c3a3f3f8803cfacd694e5b520f077b3c  UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review.md
c71622f87994e616b76d9e557cfb2fd71db6a26f158b523c22af0951d096f8c2  UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review_Addendum.md
6b046310b1669d5bf1fe634b16b85f4f3575fecd809b9774e0e753a05ec8b9c0  UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md
e6770f68ca6af311f058ce0010f0ec6f6ee88cf5727cfa013e99b3ddb24f3cfe  UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md
```

### Implementation

Under `.dev/wt11a/src/upms/`:

```text
6cb43df60d1b00ff12397dd14b0a8dd0751e3e1bf69a4fc6d1768fd6c503e9ff  README.md
ac02b442053251ae9b079c61433f68869045c0f5259f390bf8006ff43138b4b4  search.py
afce0931d00f05b614bb7f84a585ca299338b87ebe1fd13841580edeaace01c4  delivery.py
b24500d0d427302921d4347a9f8c4754a5fc416bcbd16f8a2ea9f33324bfa80c  release.py
e55e0da72974b0ac948527afd7d0ae03ed3b3a9476ac5198ec0eb88cf3e734ab  reads.py
6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05  refsize.py
e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005  tokens.py
8a33a3228898177e2d9aa98b526bdf2eb368f1e507a24457a937b6f3959c82fe  ids.py
261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6  lexical.py
54c33a4f5ee0ceadd6b025f65cf39466e5f4ed15fc6e90c321c32986607c1a0a  daemon.py
6629e556794573b57224c4d626156c949cb4bad46cb3b256e973606061fbaa88  cli.py
2c091c947b2b799404e1b5d79791c4f21ad6329c3b6fc516ed26a86998daf70d  db/migrate.py
891fc9fdec23ae30bed2a0f9ad6591d563b7d0e6c6d8d265190089b3f187bd7c  db/migrations/0023_structure_size.sql
```

### Tests and author evidence

Under `.dev/wt11a/tests/`:

```text
d15a42c47a6b9d97e4e73366121ad8820986f4b0aec7ecaa1b5cb0bbea0b8a5b  README.md
be73fb1173b512b4d828fd08876cadf1d7e795b2949e714311ef9e5cf2bc1f7c  review_mutants.py
56c36130311e2689a8202440ce72b6802e58d3476e6e914d318f164719af0a69  test_increment11a.py
95c78ee036dc5e57bdac7702d58d328f9f81a49b1b2154f31f31fe96021d0791  test_increment11a_db.py
28e6da25b619fdd9955b4f16b74f83eb9d444aa9167ce8912a0a4ca9fb188745  test_increment10b.py
119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453  test_increment10b_db.py
f6fd09bb29d620f157eb9cc2fa059f0e4a1d7074f8282735e0c2461fa0a79768  test_release.py
f371433d6edbfcb7353b5a611dbbfaec9cf992a194ad10485a9dcd6c752780f6  test_migrate.py
be690dd87ef8e732cc17bed54dcdda1ea8a67bccbe433f3d2f19a627d15a7f43  test_skeleton.py
ab98c830b6b4fb59a57cdd171f48f1f72eca5dc4a50ed3cc629da1dc7e2210f1  test_daemon.py
80298b043dd795645c13af65ebe73057e854122ecde84f57f569d3893a01876d  test_deletion.py
57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a  base.py
2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e  pgcluster.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  __main__.py
d4055b289b2971ac2ad16ba46ed9131e65a1825a6a3a50ee383b6116c6596731  review_mutants_result_increment_11a_d186.md
a1d0f73d47d93f84978ce4845e75cefbd0841237f367f880e66f3cc3b9835613  review_mutants_result_increment_11a_d186b.md
e24c54a9091192ecea32bf4b14d9ec5bc5a41eaadd36fafba1d6f006ee036e9d  review_mutants_result_increment_11a_d186c.md
3b2ad7480bcd6b70366f7932e997ba6c369445831b4d1cee2e3f0c59ff1e0235  review_mutants_result_increment_11a_r16.md
d2e89e34124eb8ed422794b65e106787abf1aac4134d0b0238676f6f809d706f  review_mutants_result_increment_11a_r16b.md
d7e4ce70c6c3da754a6184ce195eb70c7f7e3306171209f400208a4c34443d03  review_mutants_result_increment_11a_r17.md
ed39bd870774f6185dea2ee08a4d695e4dce3ceb015db1955b7cc21d4dcaa075  review_mutants_result_increment_11a_r18.md
```

Under `.dev/logs/`:

```text
1d88fcd0f0d87785751ed13c716c603c6ac18903c8e360cd926b4a9fbb0052e3  wt11a_unix9.log
279d567765314e0d073ba794bc3caf1c4583ba874c8f909cf1357ea92f3d3e08  i11r_d186b_mod.log
62ff30d870528b3903329385fefb6d7055b74c76af09fc064804b44403d85f4e  wt11a_unix10.log
b42ecdc273db0823c04544640c8ffdf4601b90c5f79d792fb9269f69b0a482e1  i11r_d186d_mod.log
3b3ef5433e784d7254ec218ee4b6d4ef39cf2f46596cf3bc0658b13201c3b415  wt11a_unix11.log
1562a147bbb9f82cb73ee3f70b723a0cf76334bfc28619752b1ef6f059995d4e  i11r_measure.log
```

### Review-method inputs

Under `/home/samjin/.codex/skills/`:

```text
d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  software-design/SKILL.md
111a13625cf40a70aa95cf0c3968ca8efa533bfab55ec94a772d5790b2a81b5c  scientific-formulation/SKILL.md
4de404bb9c1e24e82e0d26806b35a01b43b933e63294a54492769d6b6ec2826d  numerical-algorithm-design/SKILL.md
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  software-implementation/SKILL.md
06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6  software-design/references/architecture-and-design.md
7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1  software-design/references/workflow-and-workplans.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  software-design/references/testing-and-validation.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  software-design/references/specification-and-implementation.md
246cef460328c85c6d9ca4c0d2d45586486b70ecbf76308c7b7318f7df706f99  software-design/references/scientific-formulation.md
f41f73eb5d3acb09ce7138e3f18ca5cb9c26e90a651f13548b8eee3fa7ecf267  software-design/references/numerical-algorithm-design.md
```

