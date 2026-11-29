# UPMS Evidence Specification, Change Map (Candidate 1.62 → 1.63)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.63 is bound with D4 0.61, which states the owner's ruling D-196 on SC-11B-01 (`UPMS_Owner_Ratification_D4_0_60_Evidence_1_62_2026-11-29.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62.md` | `f614735403548a28eefbeca99043bbb222f5abec72c481ff5807620bf76804d0` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` | `f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-11B-01 | D-196, option (a): T159, X31(n) and C-10.7-3 restated, and SUPP-1 and C-12.4-1 no longer name `discover` samples; Appendix B's counts are unchanged, since C-10.7-3 stays covered |

## Edits

### 1.63.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.62

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.63

````

### 1.63.2 revision 1.63

Was:

````text
**Revision 1.62** is bound with D4 0.60 and repairs Astra's independent round three (`UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md`): Q3-8 gains a fresh snapshot, a change of eligibility and another task between a plan and its re-issue, the recovery's allowance against a page near and over the class's limit, and stored filters over the bound (F-I11BR3-03); its boundary filters are built and measured by the case itself (F-I11BR3-04).

````

Now:

````text
**Revision 1.62** is bound with D4 0.60 and repairs Astra's independent round three (`UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md`): Q3-8 gains a fresh snapshot, a change of eligibility and another task between a plan and its re-issue, the recovery's allowance against a page near and over the class's limit, and stored filters over the bound (F-I11BR3-03); its boundary filters are built and measured by the case itself (F-I11BR3-04).

**Revision 1.63** is bound with D4 0.61, which states the owner's ruling D-196 on SC-11B-01. Revision 1.62 was ratified with D4 0.60 (D-195, `UPMS_Owner_Ratification_D4_0_60_Evidence_1_62_2026-11-29.md`). X31(n), T159 and C-10.7-3 replace "at most 5 proposals, labeled": `discover` lists no proposal, states similarity as not evaluated for want of query text, and names `get_overview`, labeled, as hub orientation.

````

### 1.63.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63_Change_History.md`; for 1.55
````

### 1.63.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60.md`
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md`
````

### 1.63.5 T159

Was:

````text
Counts with units and snapshot; the unknown-structure population shown; similarity samples labeled; the final answer lists unexplored parts with sizes
````

Now:

````text
Counts with units and snapshot; the unknown-structure population shown; no similarity proposal, similarity stated `not_evaluated` with reason `no_query_text`, and `upms_get_overview` named, labeled as hub orientation (D4 §10.7, R-39; annex T159's labeled samples as D-196 reads them); the final answer lists unexplored parts with sizes
````

### 1.63.6 SUPP-1

Was:

````text
query `get_context`, `get_overview`, `discover` samples and `current_state` and `task_continuation` searches;
````

Now:

````text
query `get_context`, `get_overview`, and `current_state` and `task_continuation` searches (`discover` serves no samples, D4 §10.7);
````

### 1.63.7 C-12.4-1

Was:

````text
| Suppressed items leave get_context, overview, discover samples, current_state, task_continuation |
````

Now:

````text
| Suppressed items leave get_context, overview, current_state, task_continuation (`discover` serves no samples) |
````

### 1.63.8 X31(n) oracle

Was:

````text
(m) `escalation_required`; (n) at most 5 proposals, labeled; (o)
````

Now:

````text
(m) `escalation_required`; (n) no proposal, though many spans are similar; `similarity` is `not_evaluated` with reason `no_query_text`; `upms_get_overview` is named, labeled as hub orientation, in the result and the rendering, and is not among the next calls (D4 §10.7, R-39); (o)
````

### 1.63.9 X31 mutants

Was:

````text
for (q), the release record skipped |
````

Now:

````text
for (q), the release record skipped; for (n), a proposal served from the population and the hub label dropped |
````

### 1.63.10 C-10.7-3

Was:

````text
| C-10.7-3 | At most 5 labeled similarity proposals | T159, X31(n) | covered | residual closed by X31(n); earlier note: "at most 5" not asserted |
````

Now:

````text
| C-10.7-3 | No similarity proposal without query text, similarity stated `not_evaluated` (`no_query_text`); hub orientation named, labeled, as `get_overview`'s (D-196, R-39) | T159, X31(n) | covered | 1.63: restated for D-196 (it was "at most 5 labeled similarity proposals", closed by X31(n)) |
````

### 1.63.11 date

Was:

````text
**Date:** 28 November 2026

````

Now:

````text
**Date:** 29 November 2026

````
