# UPMS Slice 1a-core Increment 11a and D-186 Package Review, Independent Round Five (Astra)

28 November 2026 · Independent delta review · Read-only

**Reviewer:** Astra, the requested review designation; OpenAI GPT-6-family Codex, outside the Claude author family. The harness does not independently expose an exact serving-model identifier. No sub-agents participated.

**Harness:** Codex shell tools, Git, Python 3.12.16, PostgreSQL 16.15 over disposable Unix-socket fixtures, and tiktoken 0.14.0. Mutation runs used temporary source copies. Repository artifacts were not changed.

**Governing protocol:** SSDP 7.2.1, expressly assigned by implementation workplan candidate 4.

**Bound implementation:** `e7c29590ee9804ef31b16a67b9ce1edd12eebdf2`, compared with round four’s `8ea750754fef5255137b5dab833059265555cb36`.

**Independence limits:** This was not blind review. I read the previous review, the author’s repairs and tests. Different model families do not eliminate shared assumptions or fixture weaknesses.

| Recommendation | Decision |
|---|---|
| **A — Core 6.30, D2 1.14, D4 0.54 and evidence 1.56, fit to put to the owner for ratification** | **NO-PASS** |
| **B — Increment 11a at `e7c2959`, within its stated scope under that package** | **NO-PASS** |

The principal blocker is the incompatibility between preserving arbitrary accepted task references, guaranteeing a recovery call, and fitting that call inside the fixed envelope. Two further implementation counterexamples concern recovery sizing and reporting tokens for inference that never started. The explicitly deferred approval command is **not itself a blocker for this bounded increment**.

## 1. SERIOUS CHALLENGE

### SC-I11AR5-01 — High — The task-preservation rule makes guaranteed recovery unrealizable for some valid task references

**Earliest owner:** D4 specification and interface contract. Consult D3 if resolving this requires changing the envelope bound or its recovery obligation.

**Locations:**

- D4 0.54 §10.3 step 9 and §10.10.
- Core 6.30 §10.4.2 item 2.
- `src/upms/daemon.py:1529–1537`, `_budget_task`.
- `src/upms/search.py:2027–2043`, `_recovery`.
- `src/upms/delivery.py:207–222`, `envelope`.
- `tests/test_increment11a_db.py:1780–1793`.
- Evidence 1.56 Q3-2 and C-10.3-20.

**Contradiction.** The implementation accepts a UTF-8 `task_ref` of up to 128 characters, excluding NUL. The revised contract requires the offered recovery to carry that reference. It also requires an executable recovery in the envelope when no item fits, while retaining the 256-reference-token envelope bound.

Character count does not bound this reference’s token count sufficiently.

**Independent counterexample, with the pinned tokenizer:**

```python
task_ref = "🧬" * 128
search(query_text=<matching query>, max_content=1, task_ref=task_ref)
```

The task reference alone measured **384 reference tokens**. The registered handler accepted it. Delivery then removed the sole recovery call:

```json
{
  "status": "budget_limited",
  "next_calls": [],
  "next_calls_omitted": 1,
  "content_parts": [],
  "result": null,
  "sizes": {
    "content_ref": 0,
    "structure_ref": 0,
    "envelope_ref": 125
  }
}
```

There was no returned content carrying the omitted recovery or its `plan_ref`.

This is **not an observed envelope overflow**: the implementation preserves the size bound by losing the required recovery.

The author’s repeated-identifier fixture is also not a reliable assurance that 128 characters fit. The corrected independent regression run failed its unmodified test:

```text
ERROR: test_F_I11AR4_01_a_recovery_keeps_the_callers_task
  call, = envelope["next_calls"]
ValueError: not enough values to unpack (expected 1, got 0)
```

That run used the fixture’s ordinary sizer; the emoji counterexample separately establishes the failure with the actual pinned tokenizer.

**Consequence.** The original task-switching bug is repaired in calls that survive serialization, but some valid requests now lose their only recovery. The specification’s simultaneous obligations are not realizable over the accepted input domain by verbatim inclusion.

**Bounded repair.** Reconcile the contract before changing code. One admissible direction is a short, session-bound recovery reference that preserves the task context server-side; its binding and replay semantics must be specified. Alternatively, explicitly revise the accepted task-reference domain or envelope contract. Do not silently omit the call or restore default-task charging. Add pinned-tokenizer tests using high-token-density references and assert an actionable recovery, its follow-through and unchanged task attribution.

**Disposition:** Blocks A and B.

## 2. Other new findings

### F-I11AR5-01 — Medium — Recovery tests the original page’s size, not a sufficient bound for the offered re-issue

**Owner:** D4 recovery implementation.

**Locations:** `search.py::_recovery`, particularly `page(1)` and the allowance comparison; `_content`; D4 §10.10; evidence Q3-2.

**Concrete counterexample.** In a native registered-handler trajectory using the pinned tokenizer, the allowance remained **1,904** throughout both calls. No intervening release consumed it.

| Observation | Original request | Follow-up using exactly the offered arguments |
|---|---:|---:|
| Remaining task allowance | 1,904 | 1,904 |
| Estimated memory text | 14 | 14 |
| Estimated structure | 1,889 | 1,913 |
| Estimated total | **1,903** | **1,927** |
| Response | Offers `upms_search` re-issue | Returns owner escalation |
| Item released | No | No |

Both release rows had the same non-default task key and recorded `c_ref = 0`, `g_ref = 0`.

The original recovery judged that the page fitted. The newly assembled follow-up did not. `_recovery` measures the current `page(1)`; it does not establish that the different response assembled by its proposed call will fit.

**Limits of the observation.** This establishes unsuccessful recovery without an allowance or corpus change. It does not establish over-release: the release gate correctly withheld the second page. I do not attribute the entire size difference to one particular field.

**Bounded repair.** Base recovery selection on the proposed follow-up’s assembly, or on a justified conservative bound covering fields that change during re-issue. Test an unchanged allowance close to the boundary, using the pinned tokenizer and real release records. If recovery is intended to be merely advisory, revise the promise and evidence explicitly rather than treating this as successful follow-through.

**Disposition:** Blocks B’s claimed recovery conformance; the task-attribution repair itself survives this probe.

### F-I11AR5-02 — Medium — A pre-inference token-cap refusal reports tokens as used

**Owner:** D4 implementation of the stated accounting rule.

**Locations:**

- `search.py:683–684`, `_query_vector`.
- `search.py:1223`, assignment to `out.internal_tokens`.
- D4 0.54 R-27.
- Evidence 1.56 Q3-5 and C-10.3-19.

The early branch returns the input’s token count even though inference has not started:

```python
if count > cap_tokens:
    return None, "internal_tokens", count
```

**Concrete counterexample.** Through the registered handler, with the real bound model tokenizer:

```python
search(
    query_text="word " * 2001,
    routes={"lexical": <short matching term>},
    consequence_class="orientation",
)
```

I instrumented the inference entry point to fail if called. It was called **zero times**. The returned result nevertheless contained:

```json
{
  "budget": {
    "internal_tokens": {
      "status": "exact",
      "unit": "embedding_token",
      "value": 2002
    }
  },
  "similarity": {
    "status": "unevaluated",
    "reason": "internal_tokens"
  }
}
```

R-27 says internal tokens are counted only for inference that started. This is a distinct non-starting branch from capture-priority, worker-saturation and disk-admission refusals.

**Bounded repair.** Report zero used inference tokens on this branch while retaining the token-cap reason. If the rejected input size is useful, report it separately as required or estimated tokens. Add a real-handler test for this branch and a mutant restoring the erroneous count; retain a positive assertion that started inference reports its tokens.

**Disposition:** Blocks B’s conformance to the newly inventoried rule. This challenges the implementation, not the coherence of the D1/D2 accounting distinction.

### F-I11AR5-03 — Low — Q3-1 retains contradictory refusal-envelope assertions

**Owner:** D4 evidence specification.

**Location:** Evidence 1.56 §4.14, Q3-1, line 397.

The revised oracle says a refused new search carries **no structure fields**, then ends by requiring **every `search` envelope** to carry `structure_ref` and `structure_limit`.

**Concrete counterexample.** A new search without `query_text` returns the specified refusal, with neither structure field. My handler probe reproduced that behavior. It satisfies D4 0.54 and Q3-1’s new refusal assertion, but violates Q3-1’s final universal assertion.

The trajectory column also does not explicitly name the newly asserted empty-result and refused-new-search stimuli.

**Bounded repair.** Change the final quantifier to non-refused search envelopes and explicitly add those two trajectories. Publish a new frozen evidence revision/change map.

**Disposition:** A package correction is required. This is not an additional implementation defect and would not independently justify a high-severity blocker.

## 3. Dispositions of round-four findings

| Round-four finding | Round-five disposition |
|---|---|
| **SC-I11AR4-01 — Oversized-group contract** | **The identified omission is repaired.** D4 now states the inside-group cut, continuation and rendering consequence. A scaled real-handler probe with two identifier-matched candidates and cap 1 continued inside their group and released both exactly once. This does not execute the complete production-size Q3-7 trajectory. |
| **F-I11AR4-01 — Task loss and separate-bound recovery** | **Partially repaired.** `_content` propagates task context into continuation and terminal offers; `_recovery` propagates it into re-issues and checks allowance first. Successful ordinary recovery retains a non-default task, and the insufficient-allowance/`max_content` overlap selects escalation. **Not closed overall:** SC-I11AR5-01 and F-I11AR5-01 remain. |
| **F-I11AR4-02 — Non-executable owner recovery** | **Disposed as an explicit 11a limitation.** I-212 states that the notice remains non-executable until increment 16; C-10.10-15 is partial. Operational approval and follow-through remain unimplemented and unqualified. |
| **F-I11AR4-03 — Evidence discrimination** | **Substantially repaired as evidence design, not fully closed.** Q3-7, the added Q3-4/Q3-5 trajectories, named-task trajectories and partial marks address the named omissions. The planted-marker oracle removes the query-echo false positive. F-I11AR5-02 exposes an additional non-starting inference branch; F-I11AR5-03 identifies a contradictory oracle. |
| **F-I11AR4-04 — Envelope metadata** | **Implementation repair confirmed for examined paths.** Empty answers name both returned texts. Refused new searches omit structure fields, now consistently with D4 0.54. Evidence Q3-1 needs the correction above. |
| **F-I11AR4-05 — Change-map replay** | **Closed.** Both corrected maps replay exactly, and the previously reviewed maps remain unchanged. |
| **P52-7/P52-2 residual summaries** | **Reconciled in the examined text.** D2 §14 now includes `G_ref` and structure limits; CM-1 and C-10.10-2 state the response’s structure part. |

The earlier similarity-state findings were included in the rerun search module. This review does not reopen their dispositions merely because unrelated recovery checks failed.

## 4. Escalation-gap judgment

**The declared non-executable escalation notice is an acceptable limit for increment 11a’s stated scope.**

Implementation workplan candidate 4 distinguishes branches realized in increments 8–15 from assembled contract closure at increment 16. Increment 16 owns §20’s command-line machinery. The new README and partial evidence mark now expose the gap that round four found obscured.

This accepts a staging boundary, not the escalation behavior as complete:

- No `approval_ref`, owner approval transition or successful approval follow-through was demonstrated.
- C-10.10-15 must remain partial.
- The assembled implementation must eventually demonstrate approval, the resulting budget/capability and subsequent release under the intended task.
- The notice does not cure a recovery call lost to envelope sizing or a re-issue incorrectly predicted to fit.

No owner ratification, implementation acceptance or merge follows from this judgment.

## 5. Executed and reviewed evidence

### Identity and replay

All **51 SHA-256 entries** in the frozen round-five request matched before and after execution. The implementation HEAD remained `e7c2959`; its tracked worktree diff remained empty.

Independent in-memory replay checked unique anchors and exact successor bytes:

| Transition | Edits | Result |
|---|---:|---|
| D4 0.52 → 0.53, corrected map | 28 | Exact |
| D4 0.53 → 0.54 | 11 | Exact |
| D2 1.13 → 1.14 | 4 | Exact |
| Evidence 1.54 → 1.55, corrected map | 24 | Exact |
| Evidence 1.55 → 1.56 | 21 | Exact |

### Regression

The corrected independent selection was:

```text
tests.test_increment11a
tests.test_increment11a_db
tests.test_release
tests.test_skeleton
```

**Result: 146 tests, 145 passed, one error, no skips, 220.300 seconds.**

The error was the unmodified long-task recovery test described in SC-I11AR5-01.

An earlier review command incorrectly included nonexistent `tests.test_delivery` and supplied the tokenizer directory at the wrong layout. That run reported a loader error and a tokenizer-test skip. Neither was treated as a product defect or a passing check; the command and fixture layout were corrected.

Most inherited database tests use their fixture sizer. The long-emoji and allowance-boundary counterexamples explicitly used:

```text
o200k_base / tiktoken 0.14.0
446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d
```

### Mutations

I independently reran the four new `c11a_r4a_` mutants.

After the ordinary regression exposed variable envelope failure, I repeated each control/mutant pair with reproducible, distinct task references supplied by the test harness. **All four controls passed; all four mutants failed their intended assertions:**

| Mutant | Discriminated failure |
|---|---|
| `recovery_task_dropped` | Missing `task_ref` in the recovery arguments |
| `allowance_judged_last` | Re-issue offered instead of escalation |
| `terminal_task_dropped` | Terminal re-issue arguments omit the task |
| `parts_from_memory` | Empty-memory answer omits returned content-part names |

These runs establish sensitivity to those repairs. They do not establish the adequacy of the task-reference domain or recovery sizing.

### Additional probes and coverage limits

Independent probes exercised:

- Three 128-character task-reference shapes with the pinned tokenizer.
- Named-task recovery and its release records.
- A native unchanged-allowance recovery failure.
- A scaled oversized-group continuation and its release records.
- Refused-search metadata.
- A pre-inference token-cap stop with the actual model tokenizer and an instrumented inference boundary.

Exploratory probes that changed allowance during a call, used an unsupported filter, or failed to create an oversized candidate group were not used as acceptance evidence.

I reviewed the author’s 981-test and 21-mutant records but **did not independently reproduce those entire selections**. I did not execute the full 201-candidate Q3-7 case, qualify multi-scope database behavior, close the multi-item terminal-group route, or independently complete every newly designed evidence trajectory.

## 6. Authority and recorded tensions

The accepted-current authority remains the owner-ratified D1 1.22, D2 1.11, core 6.29 with retrieval annex 6.28, and D4 0.51/evidence 1.53. D-186–D-190 supply direction; they do not ratify this candidate package by hash or accept its implementation.

The proposed `C + G` task charge remains coherent in principle and expressly awaits owner ratification. The delta did not reveal a new contradiction in D2 1.14’s treatment of `G`. That assessment does not override the recovery counterexamples.

I searched local active/archive workplans and semantic history using authority revision names, relevant clauses and finding identifiers, including D1 1.22/F-46, D2 1.11 and its predecessor accounting history, SC-I11A-01 through -03, SC-R10-A/B and P52-7. I followed the relevant owner-question, decision, ratification and previous-review records. A live query of all visible GitHub issues returned an empty list.

| Recorded tension | Recorded asserter and status | Treatment here |
|---|---|---|
| Owner Questions 16 §8, SC-I11A-01; D2 §6, core §10.2, D4 ordering | Claude’s record attributes the challenge to Astra; owner question remains open | No baseline-ordering qualification |
| SC-I11A-02; absence precondition and similarity availability | Same attribution; stronger implementation reading recorded, owner question open | Conservative behavior is not owner disposition |
| SC-I11A-03; valid-time filtering | Same attribution; refusal implemented, capability question open | No valid-time capability inferred |
| Owner Questions 16 §11; core §7.4, D1 F-46.2 and eligible-statistics/coverage rules | Claude records competing per-entry/per-segment readings and requests a D3 decision | Shared-index interpretation remains unresolved |
| SC-R10-A/B | Claude’s decision record reports owner direction in D-186/D-188 | Direction retained; realization independently checked |
| D1 ratification’s F-D122-01 and D2 ratification’s F625-01 | Recorded editorial residuals | Not treated as runtime blockers or silently erased |

This was a targeted search, not an exhaustive reconstruction of every historical review. No inaccessible private correspondence or external issue store was assumed empty. No additional unraised D1/D2 tension was established within the searched delta; the new behavioral findings are routed to D4.

## 7. Required disclosures

**Material findings:** SC-I11AR5-01 and F-I11AR5-01 through -03.

**Realized results and null envelope:** Yes. I produced, ran and reviewed diagnostic results and prepared review evidence. Materiality was judged against truthful accounting, preserved task context, actionable recovery and discriminating acceptance evidence. I found no new empirical result about retrieval quality. Calibration, scientific usefulness, production latency, full confidentiality qualification, approval execution and full Gate 1a-core closure were outside the realized evidence.

**Variants:** More than one variant was evaluated: the unchanged implementation and four intentional repair mutants. Input exploration included three long-task shapes, a six-setting native allowance sweep, a subsequent native boundary probe, and the disclosed exploratory probes. The native boundary witness was found on that subsequent probe’s first attempt. The reproducible-reference mutation reruns reused the author’s tests; they were not held-out evaluation. Earlier author/reviewer search history was reviewed only partially, so no total campaign-wide trial count or selection-independent success rate is claimed.

**Retention:** No product retention/projection behavior changed. This response is the review record; temporary databases and mutated copies were disposable fixtures. No repository review file was written under the read-only instruction. Repository filing of this record remains for the owner or authorized author.

**Revisit conditions:** Resolve the task-reference/envelope contract; retain an actionable same-task recovery for the valid input domain; make recovery sizing sufficient for its offered call; correct pre-inference token reporting; reconcile Q3-1; then rerun the affected tests and concrete counterexamples. The declared increment-16 approval obligation remains separate.

## 8. Files and SHA-256 bindings

The complete supplied **51-file identity manifest** is incorporated from:

```text
workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent_5.md
84bf087eb6d6f2f46d83a6095b40d39307619bd062ecbc085cd07fa7d30da1e7
```

Every entry was independently verified. Identity verification does not mean every historical file received a fresh semantic review.

The following lists the principal documents inspected by relevant clauses, maps or excerpts. Paths in this block are relative to `workplans/active/`.

```text
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  UPMS_Retrieval_Method_D2_Candidate_1_11.md
77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a  UPMS_Retrieval_Method_D2_Candidate_1_14.md
9a3fad28a4c3008977d028d26e1184899b513d7e95c7eaed2fdbb20c69726741  UPMS_Retrieval_Method_D2_Candidate_1_14_Change_History.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  UPMS_Architecture_Manual_Review_Candidate_6_29.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7  UPMS_Architecture_Manual_Review_Candidate_6_30.md
541ed5477aa641af302b09b3919b7e57a7b5bbeadf8c9e39105bc136b7926848  UPMS_Architecture_Manual_Candidate_6_30_Change_History.md
5d96a60793650ffde6d78aa37b1d9a4580bbdc7bea6f7bf61e4c8d792e997a3f  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54.md
d330c87a7be98af14cce25ae75c81155917ed4ada7132b75d70db8db247f5b6d  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54_Change_History.md
b417cb4c0ec628110374d03b1c8e6ee23f30d7ba6fcd2e358039a17858aa3079  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History_Corrected.md
2c6963fe6cb05f79a88c636512fbba60c03cd79a215e85c26d8e5477063c89e5  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56.md
5a7e40a7f7275301f572c8ff97a1fade9cce61cee90cadd016f340cde07a9613  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56_Change_History.md
4399c8b334a69d27544dd3ef027d65c4b573621ee0dbb8f7b59582fde84caa96  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History_Corrected.md
98751531adcdea0ae75289340617f9ef429fa59b9c0b4b69a7af2ca3bebfd63a  UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent_4.md
d47a67834fb86ad1c16389bf3a14b2209a5ac9a55613814e8ee8190fd5c415ff  UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md
a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c  UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md
33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160  UPMS_Owner_Questions_16_2026-11-27.md
4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809  UPMS_Owner_Questions_17_2026-11-28.md
0ebd1a6025401b1a8d991020e7ee2365a2e1fd20d916a8ba4c1e338d444d4922  UPMS_Owner_Questions_18_2026-11-28.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf  UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md
```

Replay predecessors D4 0.52/0.53, D2 1.13 and evidence 1.54/1.55 are bound by the verified request manifest. The supplied author logs, mutant-result record and replay script are likewise bound there.

Explicitly inspected implementation and fixture files follow; paths are relative to `.dev/wt11a/`. This is not a list of every dependency imported during execution.

```text
7771911359a0b52e278004edf0e72731764db285efbe8eb643a8ed16fcc3cb10  src/upms/search.py
977893d6d82a86b893d3a7c72809dad95f8b61fc1a7518032c1be1773351135c  src/upms/delivery.py
54c33a4f5ee0ceadd6b025f65cf39466e5f4ed15fc6e90c321c32986607c1a0a  src/upms/daemon.py
6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05  src/upms/refsize.py
9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc  src/upms/index.py
69cdc7df5726d8e757ba7657db958f78a41ee8cde71983613e6413dfe9167e2c  src/upms/embedding.py
f71d7babfb74570dcfa90b89c6b51d22871e13edc43a6a6f76ce2b9bfa11b432  src/upms/README.md
552d2ec1da01c82d704066fc3de89d40d866c55cf829ec9c194843dd535e57c6  tests/test_increment11a_db.py
71f2d68ac1af3497795b542b2d819b9191414e6522924e29b79a048b01e011f8  tests/review_mutants.py
da1fc6897409601c76a6c3c47abb0d2c8c99c44dd6871f47880c0d133d99c7d3  tests/README.md
57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a  tests/base.py
2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e  tests/pgcluster.py
ab98c830b6b4fb59a57cdd171f48f1f72eca5dc4a50ed3cc629da1dc7e2210f1  tests/test_daemon.py
119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453  tests/test_increment10b_db.py
28e6da25b619fdd9955b4f16b74f83eb9d444aa9167ce8912a0a4ca9fb188745  tests/test_increment10b.py
be690dd87ef8e732cc17bed54dcdda1ea8a67bccbe433f3d2f19a627d15a7f43  tests/test_skeleton.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  tests/__main__.py
```

Additional repository bindings:

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a  history/SEMANTIC_EVOLUTION.md
d1a943c467fbbb74a075b5d29df28551215b05bf144d40b2ae6c5fda5defc5ef  .dev/wip/d452/replay.py
```

Prior memory was used only for review-process guidance. Current identities, authority records and reported observations were checked in this turn.

