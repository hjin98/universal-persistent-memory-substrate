# UPMS D4 Specification, Change Map (Candidate 0.60 → 0.61)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.61 states the owner's ruling D-196 on SC-11B-01 (`UPMS_Owner_Ratification_D4_0_60_Evidence_1_62_2026-11-29.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60.md` | `e87c56c02c6c3924f24b877a8f3166d68d776616a0aa705e38ab172542c3a1be` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md` | `c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-11B-01 | D-196, option (a): §10.7 serves no similarity proposal without query text and names `get_overview` as hub orientation; reading R-39; §12.4 suppression sentence and §25's reopen trigger follow |

## Edits

### 0.61.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.60

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.61

````

### 0.61.2 kind: revision 0.61

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.62. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60_Change_History.md`;
````

Now:

````text
Revision 0.60 was ratified with evidence 1.62 (D-195, `UPMS_Owner_Ratification_D4_0_60_Evidence_1_62_2026-11-29.md`). **Revision 0.61** states the owner's ruling D-196 on SC-11B-01 (§10.7, reading R-39): `discover` serves no similarity proposal, since it carries no query text, and states similarity as not evaluated; hub orientation is served by `get_overview`, which the `discover` answer names, labeled. It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.63. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61_Change_History.md`;
````

### 0.61.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` (the acceptance evidence)
````

### 0.61.4 §10.7 no proposals; hub orientation

Was:

````text
the count of spans whose structure is unknown (unprocessed, `und` or n-gram only); and at most 5 similarity proposals, labeled.
````

Now:

````text
the count of spans whose structure is unknown (unprocessed, `und` or n-gram only); and no similarity proposal. A proposal is defined only against a query vector (§10.3 items 4 and 5), and `discover` carries no query text, so the answer lists none and states similarity as `not_evaluated` with reason `no_query_text` (D-196). Hub orientation is served by `get_overview` (§11.1), which `discover` does not recompute: its answer names `upms_get_overview`, labeled as hub orientation, in its result and its rendering, counted as content as every result other than `search`'s is (§10.10), and not among its next calls, so the envelope is unchanged (reading R-39).
````

### 0.61.5 §12.4 suppression: no discover samples

Was:

````text
suppressed items leave `get_context`, `get_overview`, `discover` samples and `current_state` and `task_continuation` searches;
````

Now:

````text
suppressed items leave `get_context`, `get_overview`, and `current_state` and `task_continuation` searches (`discover` serves no samples, §10.7);
````

### 0.61.6 R-39

Was:

````text
| R-38 | A `discover` re-issue by `plan_ref` names a `discover` plan of the same session, goes by itself, counts afresh under a new plan and starts at the first page. So a page none of whose cells fits under `max_content` is obtained by starting over with a larger `max_content` | F-I11B-01: a recovery that copied the caller's filters exceeded the 256-token envelope for valid filters, and the envelope dropped the only call. D-193 extends D-187's re-issue to `discover`. Astra measured at most 188 reference tokens for the recovery envelope over six task-reference shapes at their bound | A larger envelope bound, or a continuation that fits it |

````

Now:

````text
| R-39 | `discover` carries no query text, so it serves no similarity proposal and states similarity as `not_evaluated` with reason `no_query_text`. It computes no hub orientation: its answer names `upms_get_overview`, labeled as the hub orientation of annex R14 item 1, outside its next calls | SC-11B-01: a proposal is defined only against a query vector, and R14 item 1 asks for a sample of proposals and hub orientation in the broad step, and annex test T159 labeled similarity samples. D-196 rules option (a) and reads R14 item 1, and T159 with it, so for this slice; the annex text is unchanged until its next revision states the reading | A query-less sample is wanted (medoids, a random or a most-recent sample of eligible records), which needs its own design under annex R5 and an owner decision |
| R-38 | A `discover` re-issue by `plan_ref` names a `discover` plan of the same session, goes by itself, counts afresh under a new plan and starts at the first page. So a page none of whose cells fits under `max_content` is obtained by starting over with a larger `max_content` | F-I11B-01: a recovery that copied the caller's filters exceeded the 256-token envelope for valid filters, and the envelope dropped the only call. D-193 extends D-187's re-issue to `discover`. Astra measured at most 188 reference tokens for the recovery envelope over six task-reference shapes at their bound | A larger envelope bound, or a continuation that fits it |

````

### 0.61.7 §25 reopen trigger

Was:

````text
the routed recovery defects of R-37 are repaired, which needs their calls' fit and task attribution tested; or any reading of §24 is found to change a parent.
````

Now:

````text
the routed recovery defects of R-37 are repaired, which needs their calls' fit and task attribution tested; a query-less similarity sample or a computed hub orientation is wanted in `discover` (R-39, D-196); or any reading of §24 is found to change a parent.
````

### 0.61.8 date

Was:

````text
**Date:** 28 November 2026

````

Now:

````text
**Date:** 29 November 2026

````
