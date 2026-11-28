# UPMS Slice 1a-core Increment 11a and D-186 Package Review, Independent Round Seven (Astra)

28 November 2026 · Independent delta review · Read-only

**Reviewer:** OpenAI GPT-6-family Codex; “Astra” is the requested designation. The harness does not independently expose the precise serving-model identifier. No sub-agents participated.

**Harness:** Codex shell tools, Git, Python 3.12.16, PostgreSQL 16.15 using disposable Unix-socket fixtures, and tiktoken 0.14.0. Counterexamples used the pinned `o200k_base` encoding:

```text
446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d
```

**Governing protocol:** SSDP 7.2.1, explicitly assigned by implementation workplan candidate 4.

**Subject:** `dd1b64e3d12d386ff8802050c2ebd5f723db49b4..b59509f1471d1a5601205b493318738830abf6c9`.

**Independence:** Outside Claude’s author family, but not blind. Author explanations, tests and preceding reviews were available; shared assumptions and fixture weaknesses remain possible.

## 1. SERIOUS CHALLENGE

### SC-I11AR7-01 — High — R-37 does not establish its all-operation recovery guarantee

**Earliest owner:** D4 specification and executable-evidence contract.

**Locations:**

- D4 0.56 §10.3 step 9, §10.10 and R-37.
- Evidence 1.58 C-10.3-21, marked `covered`.
- `.dev/wt11a/src/upms/deletion.py:336–340`.
- `.dev/wt11a/src/upms/delivery.py::Delivery.envelope`.

The serialized-reference bound repairs the demonstrated search and coordination-expansion failures. It does not bound the complete recovery call for every operation.

`delete_preview` constructs its recovery by copying the original arguments, including the complete target list:

```python
{"tool": "upms_" + operation,
 "args": {**args, "max_content": CLASS_LIMITS["recall"]}}
```

Individual identifiers have fixed length, but their **number** is variable. R-37’s reopening condition—“a recovery that carries more than one reference”—already exists in the submitted implementation.

**Executed counterexample:** create ten notes authored by the requesting agent, then call through the registered daemon handler:

```python
delete_preview(
    targets=ten_revision_ids,
    request_id=new_id(),
    max_content=1,
    task_ref='"' * 31,
)
```

The task reference is **31 characters and exactly 32 serialized reference tokens**. The request is accepted. The envelope with its sole recovery call measures **337 tokens**. Delivery removes the call:

```json
{
  "status": "budget_limited",
  "error": null,
  "content_parts": [],
  "counts": {"total": 10},
  "next_calls": [],
  "next_calls_omitted": 1,
  "result": null,
  "sizes": {"content_ref": 0, "envelope_ref": 99}
}
```

Both returned content texts are absent. No deletion was confirmed or executed.

| Targets | Task reference | Envelope before omission | Recovery retained |
|---:|---|---:|---|
| 1 | 31 quotes, 32 serialized tokens | 180 | Yes |
| 3 | Same | 217 | Yes |
| 5 | Same | 253 | Yes |
| 10 | Same | 337 | **No** |
| 10 | `"task"`, 3 serialized tokens | 312 | **No** |

Sizes are observations of these runs; generated identifiers vary. The short-reference control shows that further tightening `task_ref` cannot repair this cause.

**Consequence:** R-37’s universal fit claim is false for the submitted operation set. C-10.3-21’s coverage claim exceeds the search and coordination-expansion evidence. This is loss of the required recovery, not emission of an oversized envelope.

**Bounded repair:**

1. Correct R-37 and the evidence coverage statement to identify the call shapes actually bounded.
2. Give variable-argument recovery a bounded representation—for example, a session-bound reference to the recorded preview/request—preserving authorization, target identity, task attribution and replay semantics.
3. Test the complete envelope and follow-through with multi-target previews and accepted boundary references. Inspect the sibling constructors that copy complete arguments, including fresh-preview and deletion-status recovery.

The deletion implementation defect predates this delta. The **new package claim** that the shared reference rule establishes recovery fit across operations does not survive it. Route the executable repair to deletion/shared delivery; do not describe it as a new search regression.

**Disposition:** Blocks recommendation A. It also prevents unconditional approval of B **under the submitted package’s shared-recovery claim**.

## 2. Additional finding

### F-I11AR7-01 — Medium — Ordinary event expansion loses task attribution on recovery

**Owner:** D4 expansion and task accounting.

**Locations:**

- `.dev/wt11a/src/upms/reads.py:445–455`.
- D4 0.56 §10.10’s per-task allowance.
- Core §10.4.2 item 2.
- D2 1.11 and proposed 1.14 §10.7’s per-task release accounting.

Coordination expansion preserves `task_ref`; ordinary event expansion does not. Its no-content-fit recovery contains `revision`, `detail` and `max_content`, but omits the accepted task reference. Its continuation constructor also omits it.

**Executed counterexample:**

```python
expand(
    revision=agent_authored_note,
    detail="full",
    max_content=1,
    task_ref='"' * 31,
)
```

Follow each returned call exactly, without adding or changing arguments:

| Step | Status | Content tokens | Recorded task | Named task remaining |
|---:|---|---:|---|---:|
| Original request | `budget_limited` | 0 | Named task | 50,000 |
| First offered recovery | `budget_limited` | 0 | `default` | 50,000 |
| Second offered recovery | `complete` | **1,293** | **`default`** | **50,000** |

The response remained within its individual content bound, but the generated recovery chain changed the task receiving the charge.

**Consequence:** retained recovery is insufficient if following it changes task attribution. The release ledger and named-task allowance no longer represent the originating task’s recovery chain.

**Bounded repair:** carry the original task reference through event-expansion recovery and continuation calls, or bind and restore it through a compact server reference. Assert equal task keys in the original and follow-up release records, and test near exhaustion of the named allowance.

Static sibling inspection also found context-dropping recovery constructors in overview fallback and `explain_access`; those were not independently exercised here and require applicability checking.

**Disposition:** Pre-existing adjacent-operation defect, routed to expansion/shared delivery. It is not attributed to the nine-file 11a delta and is not independently used to turn a search-local pass into a failure.

## 3. Round-six dispositions

| Finding | Round-seven disposition |
|---|---|
| **SC-I11AR6-01 — Raw counting misses JSON escape expansion** | **Closed for the demonstrated search defect.** The original 128-quote, newline, tab and emoji references are refused. Accepted boundary references retain executable recovery and preserve their task. The broader recovery claim remains challenged by SC-I11AR7-01. |
| **F-I11AR6-01 — Margin regression can pass without the margin** | **Closed for the identified evidence defect.** The fixed-page test passes the candidate and rejects both a zero margin and a recovery calculation that ignores the unchanged margin. |
| **F-I11AR6-02 — Coordination expansion loses oversized recovery** | **Closed for the identified route.** Oversized references are refused. A boundary reference retains `upms_expand`, and following its index call returns content with the reference preserved. Ordinary event expansion is a distinct finding above. |

Pinned-tokenizer search probes produced:

| Reference | Serialized tokens | Result |
|---|---:|---|
| 128 quotes | 129 | `plan_invalid{reason: task_ref}` |
| 128 newlines | 130 | Same refusal |
| 128 tabs | 130 | Same refusal |
| 128 DNA emoji | 386 | Same refusal |
| 31 quotes | 32 | Recovery retained; follow-up returned the item |
| 30 newlines | 32 | Same |
| 10 DNA emoji | 32 | Same |
| 128 `x` characters | 18 | Same |

The four refusal envelopes measured **105–110 tokens**, retained their error and read-scope statement, and carried no content.

The earlier round-five dispositions are unchanged. The margin remains an **advisory prediction under R-36**, not a proven bound on reissued-page variation.

## 4. Recommendations

| Recommendation | Decision |
|---|---|
| **A — Core 6.30, D2 1.14, D4 0.56 and evidence 1.58, fit to put to the owner for ratification** | **NO-PASS** |
| **B — Increment 11a at `b59509f`, within its stated scope under that package** | **NO-PASS as submitted under that package** |

A is blocked by the false all-operation fit argument and overstated evidence coverage.

For B, **the round-six search repairs pass the examined trajectories, and no new search-local implementation blocker was established**. The remaining blocker is the package dependency and its claimed shared-recovery closure. This does not reassign pre-existing deletion or event-expansion defects to the search delta. A corrected package must state their ownership and limits accurately before B can receive an unconditional recommendation under it.

Neither recommendation ratifies text, accepts implementation, closes a gate or authorizes a merge.

## 5. Executed evidence and limits

### Identity and change maps

All **65 manifest entries** matched before and after execution. HEAD remained:

```text
b59509f1471d1a5601205b493318738830abf6c9
```

The tracked worktree diff remained empty; pre-existing untracked files were preserved.

Independent in-memory replay checked unique replacement anchors and exact successor bytes:

| Transition | Edits | Result |
|---|---:|---|
| D4 0.55 → 0.56 | 6 | Exact |
| Evidence 1.57 → 1.58 | 8 | Exact |

### Regression

Independent regression selection:

```text
tests.test_increment11a
tests.test_increment11a_db
tests.test_skeleton
tests.test_coordination
tests.test_overview
tests.test_release
```

**217 tests passed, no skips, 263.669 seconds.** These tests predominantly retain their declared stand-in sizing.

A separate selection ran the **14 `OwnerD186` tests with the pinned tokenizer**, plus the 12 increment-11a unit tests:

**26 tests passed, no skips, 8.231 seconds.**

The custom recovery probes also used the pinned tokenizer.

### Dispatcher and mutant checks

A dispatch-boundary probe exercised all **24 registered operations allowing the MCP transmitter**, with downstream handlers replaced by sentinels. Every oversized reference was refused before the sentinel; every accepted boundary reference reached it. This establishes dispatcher coverage, not successful execution of all 24 operations.

| In-memory variant | Result |
|---|---|
| Zero reissue margin | Fixed-page test failed |
| Margin unchanged but omitted from `_recovery`’s calculation | Fixed-page boundary assertions failed |
| Raw task-reference counting | Intended escaped-reference test failed |
| Exact dispatcher-check bypass | Intended coordination-expansion test failed on both oversized references |

An exploratory unconditional-fit helper mutant also failed, but changed the test’s boundary-construction helper. It is weaker evidence than the subsequently executed exact dispatcher bypass.

The first custom probe terminated on **my malformed string protocol ID** after completing its search and expansion checks. Its initial deletion previews correctly refused records the agent lacked write authority over. I reran with integer protocol IDs and agent-authored records; the reported deletion counterexample comes from that completed run.

### Coverage limits

I inspected the author’s 312-test, 987-test and 25-mutant records; I did not independently reproduce those complete selections.

This review does not qualify production performance, retrieval quality, the margin statistically, multi-scope database behavior, the full oversized-group trajectory, the untested multi-item one-key-group terminal route, owner approval execution, full confidentiality or assembled Gate 1a-core closure.

The stated increment-16 escalation limitation, R13-1, terminal-window limitation and other-operation content over-counting remain. None describes the lost recovery or task misattribution found here.

## 6. Authority, tensions and required disclosures

Accepted-current authority remains D1 1.22, D2 1.11, core 6.29 with retrieval annex 6.28, and D4 0.51/evidence 1.53, as bound by owner ratifications. The proposed package remains unratified. D-186–D-190 distinguish direction from hash-bound ratification and implementation acceptance.

I searched active and archived workplans and semantic history for the relied-on revisions and predecessors, including D1 1.20/1.22, D2 1.7/1.11, F-46, SC-I11A-01–03, F625-01 and F-D122-01. I followed the original review, Questions 16/17, relevant ratifications and the D-186–D-190 decision record. A live query of all visible repository GitHub issues returned `[]`.

| Tension | Asserter and recorded entries | Effect |
|---|---|---|
| **SC-I11A-01**, baseline ordering; D2 §6/core §10.2 | Original Codex/Astra review raises it; Claude’s Questions 16 §8 proposes reconciliation; Questions 17 records it open. | No ordering qualification or owner closure inferred. |
| **SC-I11A-02**, absence quantifier; D1 exact-route semantics/D4 §10.4 | Original Astra review raises it; Questions 16 records the stronger implementation and A-delta question; Questions 17 leaves wording open. | Stronger behavior does not ratify the interpretation. |
| **SC-I11A-03**, valid-time capability | Original Astra review raises it; Questions 16 proposes removing the capability; Questions 17 records it open. | Refusal remains a stated capability limit. |
| Questions 16 §11, shared-index tag inheritance; core §7.4/D1 F-46.2 | Claude records competing interpretations; Questions 17 records Astra’s per-entry preference and invalidation concern. | No shared-index interpretation accepted here. |
| **SC-R10-A/B** | Claude’s questions raise them; Claude’s owner-decision record reports D-186/D-188 dispositions in direction. | Candidate realization remains reviewable. |
| **F-D122-01**, **F625-01** | Ratification records retain editorial debt; D-135 classifies F625-01 accordingly. | Those recorded dispositions are retained. |

No additional **pre-existing, unraised** D1/D2 tension was established in this targeted search. Private correspondence and inaccessible external records were not assumed empty. Recorded owner statements above are attributed to their document asserters; the writing account alone does not establish who made a decision.

**Material findings:** SC-I11AR7-01 and F-I11AR7-01. The latter bears on D2’s per-task accounting through D4’s expansion implementation; neither finding establishes that D1 or D2 itself is defective.

**Realized results and null envelope:** Yes—diagnostic tests, counterexample trajectories and review evidence were produced, run and reviewed. Materiality was judged against available recovery, preserved task attribution, truthful accounting and discriminating evidence. No empirical retrieval-quality conclusion was established. Scientific usefulness, calibration, production performance and full-system qualification were materially unexamined.

**Variants:** Six executable configurations were evaluated: the unchanged candidate and five in-memory mutants—zero margin, unused margin, raw counting, unconditional-fit helper and exact dispatcher bypass. The 24 sentinel-handler checks were instrumentation configurations, not candidate implementations. Input exploration included eight search-reference shapes, coordination and event expansion, four deletion target counts with a short-reference control, and two synthetic search-envelope size stresses. Inputs were selected adaptively for falsification; fixtures were reused, with no held-out qualification set. Earlier author/search history is incomplete, so these are this review’s counts, not the project’s total search.

**Persistence:** This response is the requested Markdown review record. No repository review file or frozen candidate was written. The review custodian should retain it as the new round-seven record; filesystem persistence remains unperformed.

## 7. File identities

Paths are relative to the repository. Inspection was targeted; hashing does not imply full semantic review.

The complete **65-file, file-by-file SHA-256 manifest in §7** of the following frozen request is incorporated into this record. Every entry was independently verified twice:

```text
workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent_7.md
6c49853b2153006336171813c50b77e5e052eda6209ca998b6768aaceadee181
```

That manifest binds the inspected package, predecessor texts and change maps, round-four scope, round-six review, owner questions/decisions, nine changed implementation/evidence files and author logs.

Principal decision inputs:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_56.md` | `43a261039503db9b76bd7b690d626d6ad2963427cc775420c20d24cddf970810` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_58.md` | `056319c65d866aef7f9bf6cc6ca4fd36bbb20a76165d2c8073b02bfa37e5d7f4` |
| `.dev/wt11a/src/upms/daemon.py` | `776779a9998bad52514a81c9a123d536ee78bafbfb7e588df9b693a56189d67b` |
| `.dev/wt11a/src/upms/delivery.py` | `e202f9acf80a06a0655d943433a013c16221c9e6d84ee9ebfabe9cdaf5c76630` |
| `.dev/wt11a/src/upms/search.py` | `339c258e5600b9bba5c98c5143a36f65ee5f569abfbf6be577a8571e6004b53a` |

Additional inspected files outside that manifest use `A/ = workplans/active/` and `W/ = .dev/wt11a/`:

| File | SHA-256 |
|---|---|
| `A/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `A/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `A/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `A/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `A/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `A/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md` | `118a57bdbd0b5f57c96577809ad0b3e73c5f83d89465d6d28c02e0676103450a` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `W/src/upms/reads.py` | `e55e0da72974b0ac948527afd7d0ae03ed3b3a9476ac5198ec0eb88cf3e734ab` |
| `W/src/upms/overview.py` | `12194c627db8a51aa180ffff8b842128b4da112b80b25d8deeb0df9f001e1546` |
| `W/src/upms/deletion.py` | `ad4bbe6bebe42b8606680bdc088a8b7cd3bead3eeb8b7a44335f3bf6f7dfe8f3` |
| `W/src/upms/release.py` | `b24500d0d427302921d4347a9f8c4754a5fc416bcbd16f8a2ea9f33324bfa80c` |
| `W/src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` |
| `W/src/upms/ids.py` | `8a33a3228898177e2d9aa98b526bdf2eb368f1e507a24457a937b6f3959c82fe` |
| `W/src/upms/protocol.py` | `7e6e7ccea4c5b5314be59ae95c75f8a13a346e742cefd03b857a2314016d2585` |
| `W/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |
| `W/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `W/tests/__main__.py` | `ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29` |
| `W/tests/test_increment10b.py` | `28e6da25b619fdd9955b4f16b74f83eb9d444aa9167ce8912a0a4ca9fb188745` |
| `W/tests/test_increment10b_db.py` | `119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453` |
| `W/tests/test_skeleton.py` | `be690dd87ef8e732cc17bed54dcdda1ea8a67bccbe433f3d2f19a627d15a7f43` |
| `W/tests/test_daemon.py` | `ab98c830b6b4fb59a57cdd171f48f1f72eca5dc4a50ed3cc629da1dc7e2210f1` |
| `W/tests/test_deletion.py` | `80298b043dd795645c13af65ebe73057e854122ecde84f57f569d3893a01876d` |
| `W/tests/test_lifecycle.py` | `cf401e8643a1c72325744dbd1d391e515012ce680b1ec175c0801cf83c51bc26` |
| `W/tests/test_coordination.py` | `fd1d32ada089386223964a06e79eb177d52f3a6720da061bc72ab1018586e352` |
| `W/tests/test_release.py` | `f6fd09bb29d620f157eb9cc2fa059f0e4a1d7074f8282735e0c2461fa0a79768` |
| `W/tests/test_index.py` | `d381e1e30f9fa048c7fc436853ce4974d7133be32a63b60dbf612ec45e27c559` |
| `.dev/wip/i11r/run_d186g.sh` | `2bc30d39e70c66a201067115cdb0ca4537d4e565e981cf95943c9f491ed9f3f6` |

