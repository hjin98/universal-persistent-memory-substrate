# UPMS D4 Specification, Change Map (Candidate 0.58 → 0.59)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.59 states the owner's decisions D-193 and D-194 (`UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md`) on increment 11b's `discover`. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md` | `e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59.md` | `47975c8489309a8920ea4eb76db60127e94686669285d5ee79c5f9e9d91d82e8` |

## Dispositions

| Finding or decision | Disposition |
| --- | --- |
| D-193, F-I11B-01 | §10.7 states `discover`'s arguments, its `plan_ref` re-issue, its pages and its recovery by reference; reading R-38; R-37 names `discover`'s recovery |
| D-194 | §10.7 bounds the filters at 256 reference tokens, refused as `plan_invalid{reason: filters}`; an offered `discover` call on built filters only within the bound; R-33's stated limit narrowed |

## Edits

### 0.59.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.58

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.59

````

### 0.59.2 kind: revision 0.59

Was:

````text
It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.60. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58_Change_History.md`;
````

Now:

````text
**Revision 0.59** states the owner's decisions D-193 and D-194 on increment 11b (`UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md`), after Astra's independent rounds one and two of 11b (`UPMS_Slice_1a_Core_Increment_11b_Independent_Astra_Review.md`, `UPMS_Slice_1a_Core_Increment_11b_Independent_2_Astra_Review.md`): `discover` takes `plan_ref`, as `search` does, and its recovery re-issues by reference (§10.7, F-I11B-01, reading R-38); its filters are bounded in reference tokens (§10.7, reading R-33). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.61. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59_Change_History.md`;
````

### 0.59.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61.md` (the acceptance evidence)
````

### 0.59.4 §10.7 discover

Was:

````text
`discover{filters}` returns the broad step of R14 item 1: counts of eligible records by scope, month of commit time and record kind, each with its unit and the snapshot it counted; the count of spans whose structure is unknown (unprocessed, `und` or n-gram only); and at most 5 similarity proposals, labeled. A maintained count that cannot be shown to cover only eligible records is computed from E0 or withheld (R14 item 1). Narrowing is a new `search` whose plan refines the last (`refines_plan`); the final answer's execution coverage lists unexplored parts with their sizes (R14 items 3, 4).

````

Now:

````text
`discover{filters?, plan_ref?, continuation_token?, max_content?, task_ref?, detail?}` returns the broad step of R14 item 1: counts of eligible records by scope, month of commit time and record kind, each with its unit and the snapshot it counted; the count of spans whose structure is unknown (unprocessed, `und` or n-gram only); and at most 5 similarity proposals, labeled. A maintained count that cannot be shown to cover only eligible records is computed from E0 or withheld (R14 item 1). Narrowing is a new `search` whose plan refines the last (`refines_plan`); the final answer's execution coverage lists unexplored parts with their sizes (R14 items 3, 4).
- **Filters** are `search`'s (§10.1). As the answer echoes them, in their normalized JSON, they are at most 256 reference tokens of the pinned tokenizer (**initial default**). Larger filters are refused with `plan_invalid{reason: filters}` before the operation runs, so filters alone cannot put every page over orientation's limit (D-194, reading R-33). An operation that offers a `discover` call on filters it built, such as a narrowing's unexplored part on the root's filters merged with its own, offers it only when those filters are within the bound.
- **Re-issue** (D-193, reading R-38). `plan_ref` re-issues, by reference, a `discover` plan that the calling session recorded. It goes by itself: beside filters or a continuation token it is refused. It may carry `max_content`, `task_ref` and `detail`. It is judged before the filters, and an absent, malformed or foreign plan, or a plan of another operation, is refused alike with `plan_invalid{reason: plan_ref}`. The re-issue counts afresh, at the current snapshot under current eligibility, under a new plan that records `reissue_of`. It starts at the first page and is charged to its own `task_ref` through the ordinary release path (§13.1).
- **Pages.** `discover` runs at the orientation class. A page holds the longest run of cells that fits, with a continuation for the rest (§10.10). Every next call a `discover` answer offers (its continuation, its recovery and the narrowing template) carries the request's `task_ref` when it has one (§10.3 step 9).
- **No cell fits.** When the content allowance is positive but no one-cell page fits, the answer is the envelope alone, `budget_limited`. The remaining task allowance is judged first: where it cannot hold the one-cell page plus the margin of reading R-36, the one call is the owner's escalation of §10.6. Where the page is over the orientation limit, nothing is offered, since `discover` has one class. Otherwise the one call is `upms_discover{plan_ref, max_content, task_ref}`, with `max_content` the one-cell page's size plus the margin, within the class's limit. It states that size as `estimated_content_ref`. A copy of the filters could push the call out of the envelope; the plan reference fits it whatever the filters are (F-I11B-01, reading R-37).

````

### 0.59.5 §24 R-33 stated limit

Was:

````text
`discover` and `get_context`, whose answers are mostly structure, can therefore overflow orientation's limit as `search` did (SC-R10-A)
````

Now:

````text
`discover` and `get_context`, whose answers are mostly structure, can therefore overflow orientation's limit as `search` did (SC-R10-A). A `discover` answer's filters are bounded (§10.7, D-194), so they alone no longer put every page over it; an answer over many scopes still can, since its coverage lists each scope
````

### 0.59.6 §24 R-38

Was:

````text
| R-37 | With its task reference at the bound,
````

Now:

````text
| R-38 | A `discover` re-issue by `plan_ref` names a `discover` plan of the same session, goes by itself, counts afresh under a new plan and starts at the first page. So a page none of whose cells fits under `max_content` is obtained by starting over with a larger `max_content` | F-I11B-01: a recovery that copied the caller's filters exceeded the 256-token envelope for valid filters, and the envelope dropped the only call. D-193 extends D-187's re-issue to `discover`. Astra measured at most 188 reference tokens for the recovery envelope over six task-reference shapes at their bound | A larger envelope bound, or a continuation that fits it |
| R-37 | With its task reference at the bound,
````

### 0.59.7 §24 R-37 shapes

Was:

````text
the recovery envelopes of `search` (its recovery and its terminal re-issue, compact calls of a plan reference) and of coordination-record `expand` fit the 256-token envelope;
````

Now:

````text
the recovery envelopes of `search` (its recovery and its terminal re-issue, compact calls of a plan reference), of `discover` (its recovery, a compact call of a plan reference; D-193) and of coordination-record `expand` fit the 256-token envelope;
````
