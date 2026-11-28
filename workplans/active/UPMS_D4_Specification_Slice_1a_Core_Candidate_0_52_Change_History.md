# UPMS D4 Specification, Change Map (Candidate 0.51 → 0.52)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.52 realizes owner decisions D-186 to D-190 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52.md` | `36424df9b0cf9a4d1ceafd54b582bd988cc435089adda03b0366bda878309948` |

## Edits

### 0.52.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.51
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.52
````

### 0.52.2 kind: revision 0.52 and the change maps

Was:

````text
 Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51_Change_History.md`.
````

Now:

````text
 **Revision 0.52** realizes owner decisions D-186 to D-190 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`), which disposed of the Serious Challenges SC-R10-A and SC-R10-B raised in the reviews of implementation increment 11a and ruled on its open readings:
- a `search` answer counts only its memory text as content, and the structure around it has a bound of its own (§10.10, D-186);
- `search` takes `plan_ref` and no longer requires `query_text` (§10.1, D-187);
- a window whose first group no budget decides ends with one re-issue at the class with the next larger engine cap (§16, D-187);
- the engine cap covers the query embedding, per build (§10.3 step 7, D-188);
- no similarity proposal is served past a search's first cursor (§16, D-190);
- readings R-27 to R-33 record the rest.

It is bound with D2 candidate 1.12, which adds the structure part to `X(τ)`, and evidence candidate 1.54. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52_Change_History.md`.
````

### 0.52.3 date

Was:

````text
**Date:** 20 November 2026
````

Now:

````text
**Date:** 28 November 2026
````

### 0.52.4 author

Was:

````text
recorded as D-173. No subagents were used.
````

Now:

````text
recorded as D-173; revision 0.52 after the owner's rulings on owner questions 17 and 18 (28 November 2026), recorded as D-186 to D-190. No subagents were used.
````

### 0.52.5 parents

Was:

````text
which reconciles P-13's comparison with D-173 (F-D449-01); this revision is conditional on its ratification.
````

Now:

````text
which reconciles P-13's comparison with D-173 (F-D449-01); this revision is conditional on its ratification. **For revision 0.52:** D-186 to D-190 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`) and D2 candidate 1.12, which adds the structure part to `X(τ)` and bounds it (D-186); this revision is conditional on D2 1.12's ratification.
````

### 0.52.6 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54.md` (the acceptance evidence)
````

### 0.52.7 how to read

Was:

````text
"D2 §n" D2 1.11,
````

Now:

````text
"D2 §n" D2 1.11 (D2 candidate 1.12 for §2's `X(τ)` and the structure part),
````

### 0.52.8 §10.1 signature

Was:

````text
`search{query_text, semantic_text?, alternatives?, intent, consequence_class, filters?, routes?, min_position?, continuation_token?, page_size?, request_id}`:
````

Now:

````text
`search{query_text?, semantic_text?, alternatives?, intent, consequence_class, filters?, routes?, min_position?, continuation_token?, plan_ref?, page_size?, request_id}`:
- `query_text` is required on a new search. A continuation (`continuation_token`) and a re-issue (`plan_ref`) carry none (D-187).
- `plan_ref`: re-issues, by reference, a plan the calling session recorded (§10.2). A re-issue may change only `consequence_class` and `page_size`, and may carry `min_position`, `request_id`, `task_ref`, `max_content` and `detail`. Any other argument, or a plan the session did not record, is refused with `plan_invalid{reason: plan_ref}`. The re-issue records a new plan with `reissue_of` and starts at the plan's first window (D-187, reading R-32).
````

### 0.52.9 §10.3 step 7

Was:

````text
7. **Caps**: execution runs under hard caps on elapsed engine time and internal tokens; on reaching one it stops, keeps what it checked and reports the unevaluated part (D2 §7.4).
````

Now:

````text
7. **Caps**: execution runs under hard caps on elapsed engine time and internal tokens; on reaching one it stops, keeps what it checked and reports the unevaluated part (D2 §7.4).
   - **The engine cap covers the query embedding** (D-188). The query vector is computed inside the window's execution, after the exact routes, from the time they left, so it never starves them.
   - **Per build.** Each build of a response, a reassembled one too (§13.1), runs under the whole cap. So a reassembled response can spend up to four caps, and no per-request hard cap is claimed (reading R-27).
   - **Pages.** A page of a window whose vector was served recomputes it under the cap. If the page no longer reproduces the window, it is refused with `position_unsatisfied{reason: search_projection_changed}`, and the search must start again. A page of a window that had no vector states that window's reason again, without a new inference (reading R-28).
````

### 0.52.10 §10.9 query cache

Was:

````text
analyzer and embedding computations for query text may be cached by `(text, version)`.
````

Now:

````text
analyzer computations for query text may be cached by `(text, version)`. No query vector is cached: a process-wide cache of vectors computed from query text conflicts with core §14.2's plaintext rule (reading R-27).
````

### 0.52.11 §10.10 structure part

Was:

````text
so concurrent and sequential calls of one task together never release more content than it holds.
````

Now:

````text
so concurrent and sequential calls of one task together never release more content than it holds.
- **The memory text of a `search` answer** is each item's excerpt. It is counted twice, once as it appears in the JSON and once in the rendering, each copy with the pinned tokenizer on its own (D-186, reading R-33).
- **The structure part of a `search` answer** is the rest of its two content texts: identities, counts, coverage, plan, watermarks and continuation. Its size `G_ref` is the two texts' size less `C_ref`.
  - `G_ref` is at most the class's **structure limit** (**initial default**: orientation 2,500; recall 6,000; explanation and decision basis 12,000 reference tokens).
  - The task allowance is charged with both parts: a `search` answer draws down `C_ref + G_ref` (D2 1.12 §2).
  - Every other result in this slice counts its whole content texts as `C_ref`, with `G_ref` = 0.
````

### 0.52.12 §10.10 zero allowance

Was:

````text
`next_calls[]` (a narrower request, a smaller layer, or escalation, §10.6). A continuation, refetch or retry at a zero allowance gets the same answer.
````

Now:

````text
`next_calls[]` (a narrower request, a smaller layer, a re-issue at a larger class by `plan_ref` (§10.1), or escalation, §10.6). A continuation, refetch or retry at a zero allowance gets the same answer.
- **No `search` item fits.** When the allowance is not zero but no item of a `search` page fits, the answer is the envelope alone, `budget_limited`. Its one next call is executable:
  - It re-issues the plan by `plan_ref` with `page_size: 1`.
  - Where the one-item page's memory text or structure is over the class's limits, the call names the smallest class whose limits hold both. Where no class does, nothing is offered.
  - Where the class's limits hold the page but `max_content` does not, the call re-issues at the same class, since `max_content` is delivery context. Where only the remaining task allowance keeps it out, the call is the owner's escalation (§10.6).
  - It states the page's `C_ref` as `estimated_content_ref`.
  - A continuation token cannot serve here, since it does not fit the envelope beside its fixed fields (reading R-32).
````

### 0.52.13 §10.10 sizes

Was:

````text
The release record stores `C_ref` and `E_ref` (§13.1).
````

Now:

````text
The release record stores `C_ref`, `G_ref` and `E_ref` (§13.1). The envelope of a `search` answer states `sizes.structure_ref` and `bounds.structure_limit`.
````

### 0.52.14 §16 candidate cap

Was:

````text
| Candidate cap: 200 candidates | Candidate generation stops; the total is a lower bound; coverage records the event `candidate_cap` with a continuation |
````

Now:

````text
| Candidate cap: 200 candidates | Candidate generation stops; the total is a lower bound; coverage records the event `candidate_cap` with a continuation. Similarity proposals are served only by a search's first window, or by a smaller window still at its first cursor. Every later window serves none, and states the first window's similarity status: `first_window_only`, `first_window_unevaluated` or `first_window_partial` (D-190, reading R-30) |
````

### 0.52.15 §16 work budget

Was:

````text
| Work budget: 2 s of engine time | Execution stops; the total is a lower bound; coverage records `work_budget` with the unevaluated part (T166) |
````

Now:

````text
| Work budget: 2 s of engine time | Execution stops; the total is a lower bound; coverage records `work_budget` with the unevaluated part (T166). A stop while the window's first block is evaluated, with more than one group in it, continues at the same cursor with a first block of half its groups. When no smaller block can help, the window keeps what it checked, is budget-limited and offers no window continuation. That is when the stop leaves the first group undecided and the block is one group, or when the window's fixed work alone exhausted the cap. Its one next call then re-issues the plan by `plan_ref` from the first window, at the class with the next larger engine cap: orientation to recall, recall to explanation. At the largest cap, none is offered (D-187, reading R-29) |
````

### 0.52.16 §22 structure limit

Was:

````text
| Tokenizer for budgets | Reference tokens: `o200k_base` through `tiktoken` 0.14.0, pinned with its encoding file's hash (D2 §2); model tokens are not used in this slice | §10.6, §10.10, §11.1 |
````

Now:

````text
| Tokenizer for budgets | Reference tokens: `o200k_base` through `tiktoken` 0.14.0, pinned with its encoding file's hash (D2 §2); model tokens are not used in this slice | §10.6, §10.10, §11.1 |
| Structure limit of a `search` answer | Orientation 2,500, recall 6,000, explanation and decision basis 12,000 reference tokens. A one-item answer's structure measured about 1,950 with the pinned tokenizer, so orientation holds one item and recall about eight | §10.10 |
````

### 0.52.17 §24 readings R-27 to R-33

Was:

````text

## 25. Reopen triggers
````

Now:

````text

| R-27 | The engine cap covers the query embedding and applies to each build of a response. Internal tokens are counted only for an inference that started. Only a timeout within 5 ms of the deadline counts as the cap's stop. No query vector is cached | D-188 disposes of SC-R10-B. D2 §7.3–§7.4 cap "elapsed engine time", and D4 §10.3 step 7 caps execution. Round twelve of 11a found a process-wide query-vector cache at odds with core §14.2's plaintext rule | A per-request hard-cap claim, which would need a cap shared across reassembled builds; bench latency at the class caps |
| R-28 | A page of a window whose vector was served recomputes it and is refused if the window changed. A page of a window that had no vector replays that window's reason from a closed set: the cap's cut, a capture in progress, a saturated worker or a model error | D-188 accepts R13-1 as a stated limit. Reproducing a served window's proposals would need a request-scoped vector store under core §14.2 | An owner requirement that pages reproduce a served window's proposals |
| R-29 | A budget stop that leaves the first group undecided, with no smaller block to try, ends the window without a window continuation. Its last page offers one re-issue at the class with the next larger engine cap | Core §9.5 promises a continuation token, but a token at the same cursor and block would only repeat. D-187 accepts the terminal case as a stated budget limit, with one escalating re-issue | Resumable fixed work, a D3 change: segment-level resumption inside an evaluation |
| R-30 | Past a search's first cursor no window serves similarity proposals. Each later window states the first window's similarity status in its coverage | Rounds ten to twelve of 11a each found a defect in owing proposals to a later window: an exact item an earlier window released could be proposed as "not an exact match". D-190 accepts the behavior for 1a-core | A later route to similarity, such as the caller's re-issue at a larger class |
| R-31 | Readable coordination records whose key the reader cannot read are not searched. The answer names one `key_unavailable` coordination part with their count, never states absence over them, and reports the coordination count as a lower bound | Core §7.2 discloses nothing of an unreadable key, and D4 §10.4 states absence only over an evaluated population | A key projection that a reader may search without reading the key |
| R-32 | A re-issue by `plan_ref` names a plan of the same session, changes only its class and page size, and starts at the plan's first window. So a later window none of whose items fits is obtained by starting over | A continuation token, about 170 reference tokens, does not fit the 256-token envelope beside its fixed fields; a plan reference does. D-187 accepts `plan_ref` and the optional `query_text` | A larger envelope bound, or a continuation that fits it |
| R-33 | A `search` answer's memory text is its items' excerpts, each counted in the JSON and in the rendering. Its structure part has a per-class bound of its own. The task allowance is charged with both. Other results count their whole content texts as `C_ref` until they are converted, which over-counts their memory text | D-186 disposes of SC-R10-A by option (a): D2 §2 defines `C` as the memory text, and a one-item answer's structure (about 1,950 reference tokens) exceeds orientation's 1,500 | Owner-set structure limits; a result whose structure cannot be bounded per class |

## 25. Reopen triggers
````
