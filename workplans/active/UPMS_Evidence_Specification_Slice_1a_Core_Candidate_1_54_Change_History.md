# UPMS Evidence Specification, Change Map (Candidate 1.53 → 1.54)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.54 binds the evidence to D4 0.52 and D2 candidate 1.12, which realize owner decisions D-186 to D-190 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`). Each replaced passage is quoted verbatim; applied in order to 1.53, the edits give 1.54 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54.md` | `a122cfa20d8e05e6d16e571288a1541bb30dcbc9c711dadb06e8c647b64fde55` |

## Edits

### 1.54.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.53
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.54
````

### 1.54.2 kind: revision 1.54 and the change maps

Was:

````text
 Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53_Change_History.md`.
````

Now:

````text
 **Revision 1.54** is bound with D4 0.52 and D2 candidate 1.12, which realize owner decisions D-186 to D-190 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`):
- T17 and CM-5 count a `search` answer's memory text and structure part apart;
- §4.14 adds cases Q3-1 to Q3-5;
- Appendix B adds and changes the rows for D4 0.52's clauses, and its counts are recomputed.

Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54_Change_History.md`.
````

### 1.54.3 date

Was:

````text
**Date:** 20 November 2026
````

Now:

````text
**Date:** 28 November 2026
````

### 1.54.4 author

Was:

````text
recorded as D-173, without subagents.
````

Now:

````text
recorded as D-173, without subagents. Revision 1.54 was written after the owner's rulings on owner questions 17 and 18 (28 November 2026), recorded as D-186 to D-190, without subagents.
````

### 1.54.5 parents

Was:

````text
for revision 1.51, D-173 (`UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md`).
````

Now:

````text
for revision 1.51, D-173 (`UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md`); for revision 1.54, D-186 to D-190 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`) and D2 candidate 1.12 (not yet ratified).
````

### 1.54.6 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52.md` ("D4 §n")
````

### 1.54.7 T17 oracle

Was:

````text
each result's content `C_ref` ≤ min(class per-response limit, `max_content`, the task's remaining allowance), with a key offer and a preview within the recall limit and a decision-basis response within 8,000; over the task, the content released never exceeds its allowance, also under concurrency;
````

Now:

````text
each result's content `C_ref` ≤ min(class per-response limit, `max_content`), with a key offer and a preview within the recall limit and a decision-basis response within 8,000; a `search` answer's `C_ref` is its items' excerpts as released in its JSON and its rendering, its structure part `G_ref` (the rest of its two content texts) ≤ the class's structure limit, and `C_ref + G_ref` ≤ the task's remaining allowance; every other result's `C_ref` ≤ that allowance; over the task, the content and structure released never exceed its allowance, also under concurrency;
````

### 1.54.8 CM-5 oracle

Was:

````text
has a release record or a size-only accounting entry whose `C_ref` and `E_ref` equal an independent re-tokenization of what the tap captured with the pinned tokenizer (name, library version, encoding hash);
````

Now:

````text
has a release record or a size-only accounting entry whose `C_ref`, `G_ref` and `E_ref` equal an independent re-tokenization of what the tap captured with the pinned tokenizer (name, library version, encoding hash): for a `search` answer, `C_ref` the excerpts as they appear in its JSON and its rendering, each copy counted on its own, and `G_ref` the rest of its two content texts; for every other result, `C_ref` its whole content texts and `G_ref` 0;
````

### 1.54.9 CM-5 failure

Was:

````text
Sizes from bytes or another tokenizer; `E_ref` omitted from `X`;
````

Now:

````text
Sizes from bytes or another tokenizer; `E_ref` or `G_ref` omitted from `X`; `G_ref` not charged to the task allowance;
````

### 1.54.10 §4.14 cases

Was:

````text
## 5. Integration cases with the bound Codex build
````

Now:

````text
### 4.14 Cases for the owner's search rulings (D4 0.52; D-186 to D-190)

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| Q3-1 STRUCT-1 | D4 §10.10, §13.1, §22; D2 1.12 §2 | A one-item `upms_search` in the orientation class over F-MIX, with the pinned tokenizer; the same with an excerpt of more than 1,500 reference tokens; two searches under one `task_ref` | The first returns its item: `C_ref` equals the oracle's count of the excerpt's two copies, `G_ref` the rest, `G_ref` ≤ 2,500, and the release record and the envelope state both; the second is answered by a re-issue at recall; the second search's remaining allowance is the first's less `C_ref + G_ref` | Count the whole content as `C_ref`; leave `G_ref` unbounded; charge the allowance with `C_ref` only; leave `G_ref` out of the release record |
| Q3-2 REISSUE-1 | D4 §10.1, §10.10 | A page none of whose items fits: with the class's structure limit below the page's structure; with `max_content` below its memory text; with the task allowance nearly spent; a re-issue with `query_text`; a `plan_ref` of another session | The envelope alone, `budget_limited`, with one next call: `upms_search{plan_ref, page_size: 1}`, naming the smallest class whose limits hold the page in the first case, none in the second, the owner's escalation in the third; following it returns the item with `reissue_of` recorded; the last two are refused with `plan_invalid{reason: plan_ref}` | Ignore the structure in the recovery; accept any argument on a re-issue |
| Q3-3 TERMINAL-1 | D4 §16 (work budget) | A search whose window's fixed work exhausts the engine cap before its first block, in each class; one whose first block is one group that the cap stops | Each answer keeps what it checked, is `budget_limited` and has no continuation token; orientation offers one re-issue at recall and recall one at explanation, each from the first window; explanation and decision basis offer none | Offer no re-issue; escalate to a class of the same cap |
| Q3-4 FIRSTWIN-1 | D4 §16 (candidate cap) | A search with similarity hits that spans three windows: with the first window evaluated, with its query vector cut by the cap, and with its A tier partly read | No window past the first cursor serves a proposal, and each states `first_window_only`, `first_window_unevaluated` or `first_window_partial`, as the first window's evaluation was; no exact item of any window is proposed | Serve proposals past the first cursor; state `first_window_only` after an unevaluated or partial first window |
| Q3-5 INFER-CAP-1 | D4 §10.3 step 7, §10.9 | A search whose exact work leaves less of the engine cap than the inference needs; a page of a window whose vector was served, under a slowed inference; inspect the process for a query-vector cache | The inference stops at the cap as a `work_budget` stop of the similarity route; the page is refused with `search_projection_changed`; no query vector outlives its request | Give the inference its own cap; cache query vectors |

## 5. Integration cases with the bound Codex build
````

### 1.54.11 coverage §10.1–10.3

Was:

````text
| §10.1–10.3 request, compiler, execution | P-RES, T14, T141–T147, T158, Q2-1, Q2-2, PG-1, ORD-1, TOPK-1 |
````

Now:

````text
| §10.1–10.3 request, compiler, execution | P-RES, T14, T141–T147, T158, Q2-1, Q2-2, PG-1, ORD-1, TOPK-1, Q3-2, Q3-5 |
````

### 1.54.12 coverage §10.10

Was:

````text
| §10.10 content bounds, envelope and task allowance | T17, CM-1 to CM-8, I-6, RETRY-1, V-49 |
````

Now:

````text
| §10.10 content bounds, envelope and task allowance | T17, CM-1 to CM-8, I-6, RETRY-1, V-49, Q3-1, Q3-2 |
````

### 1.54.13 coverage §16

Was:

````text
| §16 resources | T17, CAP-1, T166 |
````

Now:

````text
| §16 resources | T17, CAP-1, T166, Q3-3, Q3-4 |
````

### 1.54.14 Appendix B intro

Was:

````text
The normative clauses of the **D4 specification 0.50**, one testable obligation per row,
````

Now:

````text
The normative clauses of the **D4 specification 0.50**, with the rows D4 0.52 adds or changes noted "D4 0.52", one testable obligation per row,
````

### 1.54.15 C-10.1-11 and -12

Was:

````text
| C-10.1-10 | The plan records, and the answer shows, `semantic_text` and `alternatives` | Q2-1, Q2-2 | covered | D4 0.39 |
````

Now:

````text
| C-10.1-10 | The plan records, and the answer shows, `semantic_text` and `alternatives` | Q2-1, Q2-2 | covered | D4 0.39 |
| C-10.1-11 | `query_text` is required on a new search; a continuation and a re-issue carry none | Q3-2 | covered | D4 0.52 |
| C-10.1-12 | `plan_ref` re-issues a plan of the calling session, changing only its class and page size; any other argument or another session's plan is refused with `plan_invalid{reason: plan_ref}`; the new plan records `reissue_of` and starts at the first window | Q3-2 | covered | D4 0.52 |
````

### 1.54.16 C-10.3-12 to -14

Was:

````text
| C-10.3-11 | Pages: at most `page_size` items; at most 5 proposals, places they leave to exact items, places exact items leave empty; continuations page both groups; a cut keeps exact items before proposals and is reported; `returned` counts exact items | PG-1, T165 | covered | revised for D4 0.40 (F-A39-02) |
````

Now:

````text
| C-10.3-11 | Pages: at most `page_size` items; at most 5 proposals, places they leave to exact items, places exact items leave empty; continuations page both groups; a cut keeps exact items before proposals and is reported; `returned` counts exact items | PG-1, T165 | covered | revised for D4 0.40 (F-A39-02) |
| C-10.3-12 | The engine cap covers the query embedding, computed after the exact routes from what they left | Q3-5 | covered | D4 0.52 |
| C-10.3-13 | Each build of a response, a reassembled one too, runs under the whole cap | Q3-5 | partial | D4 0.52; a reassembled build's own cap is asserted by the implementation's tests only |
| C-10.3-14 | A page of a window whose vector was served recomputes it and is refused with `search_projection_changed` when the window changed; a page of a window without a vector states its reason again without an inference | Q3-5 | covered | D4 0.52 |
````

### 1.54.17 C-10.9-10

Was:

````text
| C-10.9-9 | No reference reuse: every response carries cited spans; off for Codex | T149, CM-2 | covered | CM-2 added for D4 0.10 |
````

Now:

````text
| C-10.9-9 | No reference reuse: every response carries cited spans; off for Codex | T149, CM-2 | covered | CM-2 added for D4 0.10 |
| C-10.9-10 | No query vector is cached | Q3-5 | structural | D4 0.52; an inspection of the process, since a cache's absence is not observable through the tools |
````

### 1.54.18 C-10.10-3

Was:

````text
| C-10.10-3 | Content ≤ min(class per-response limit, `max_content`, task remaining allowance) | T17, CM-1 | covered | D4 0.10 |
````

Now:

````text
| C-10.10-3 | Content ≤ min(class per-response limit, `max_content`); content and structure together ≤ task remaining allowance | T17, CM-1, Q3-1 | covered | D4 0.10; changed for D4 0.52 |
````

### 1.54.19 C-10.10-9

Was:

````text
release record stores `C_ref` and `E_ref` | CM-5 | covered | D4 0.10 |
````

Now:

````text
release record stores `C_ref`, `G_ref` and `E_ref` | CM-5, Q3-1 | covered | D4 0.10; `G_ref` for D4 0.52 |
````

### 1.54.20 C-10.10-13 to -15

Was:

````text
| C-10.10-12 | Direct entry is not bound by §10.10 | V-35, BULK-1 | covered | D4 0.10 |
````

Now:

````text
| C-10.10-12 | Direct entry is not bound by §10.10 | V-35, BULK-1 | covered | D4 0.10 |
| C-10.10-13 | A `search` answer's memory text is its excerpts, counted in its JSON and its rendering; its structure part `G_ref` ≤ the class's structure limit; the envelope states both | Q3-1, T17 | covered | D4 0.52 |
| C-10.10-14 | A `search` answer draws `C_ref + G_ref` from the task allowance; every other result counts its whole content as `C_ref` with `G_ref` = 0 | Q3-1, CM-5 | covered | D4 0.52 |
| C-10.10-15 | No `search` item fits: the envelope alone with one executable re-issue by `plan_ref`, naming the smallest class whose limits hold the page when the class's own do not, none when no class does | Q3-2 | covered | D4 0.52 |
````

### 1.54.21 C-16-19 to -21

Was:

````text
| C-16-18 | Truncated traversal says so | T17 | covered |  |
````

Now:

````text
| C-16-18 | Truncated traversal says so | T17 | covered |  |
| C-16-19 | A budget stop inside a first block of more than one group continues at the same cursor with half its groups | CAP-1, Q3-3 | covered | D4 0.52 |
| C-16-20 | A first group no smaller block can decide ends the window without a window continuation, with one re-issue at the class with the next larger engine cap, none at the largest | Q3-3 | covered | D4 0.52 |
| C-16-21 | No window past the first cursor serves similarity proposals; each states the first window's similarity status | Q3-4 | covered | D4 0.52 |
````

### 1.54.22 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 688, later-slice 3, not-testable 22, owner-blocked 3, partial 1, structural 30, total 747.
````

Now:

````text
Counts, computed from the rows below: covered 698, later-slice 3, not-testable 22, owner-blocked 3, partial 2, structural 31, total 759.
````
