# UPMS Evidence Specification, Change Map (Candidate 1.56 → 1.57)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.57 binds the evidence to D4 0.55 and repairs Astra's independent round five (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_5_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56.md` | `2c6963fe6cb05f79a88c636512fbba60c03cd79a215e85c26d8e5477063c89e5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57.md` | `670a059248d00979472207b6602581b525e9c7e6923c38f61a7c0a3e520bdc13` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR5-01 | Q3-2's bound and over-bound `task_ref` trajectories; row C-10.3-21 |
| F-I11AR5-01 | Q3-2's margin trajectory; row C-10.10-20 |
| F-I11AR5-02 | Q3-5's token-refused inference counts no tokens; C-10.3-19 covers it |
| F-I11AR5-03 | Q3-1's quantifier excepts refusals, and its trajectories name the empty answer and the refused search |

## Edits

### 1.57.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.56

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.57

````

### 1.57.2 kind: revision 1.57

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56_Change_History.md`;
````

Now:

````text
**Revision 1.57** is bound with D4 0.55 and repairs Astra's independent round five (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_5_Astra_Review.md`): the task reference's token bound, the re-issue margin and the refused inference's tokens gain trajectories and rows, and Q3-1's refusal quantifier is corrected (F-I11AR5-03).

Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57_Change_History.md`;
````

### 1.57.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55.md` ("D4 §n")
````

### 1.57.4 Q3-1 trajectories

Was:

````text
an envelope-only `search` and an envelope-only answer of each other read |
````

Now:

````text
an envelope-only `search` and an envelope-only answer of each other read; a `search` that finds nothing; a new search without `query_text` |
````

### 1.57.5 Q3-1 quantifier

Was:

````text
in its envelope, and every `search` envelope states `structure_ref` and `structure_limit` |
````

Now:

````text
in its envelope, and every `search` envelope but a refusal's states `structure_ref` and `structure_limit` |
````

### 1.57.6 Q3-2 trajectories

Was:

````text
with the allowance short of the page while `max_content`, or the class's structure limit, also keeps it out |
````

Now:

````text
with the allowance short of the page while `max_content`, or the class's structure limit, also keeps it out; with the allowance between the page's `C_ref + G_ref` and that plus the re-issue margin; a `task_ref` of the densest text at its 32-token bound, and one over it |
````

### 1.57.7 Q3-2 oracle

Was:

````text
Every offered call carries the request's `task_ref`,
````

Now:

````text
A page within the margin of the allowance is the owner's escalation, not a re-issue; the `task_ref` at its bound keeps the recovery call in the envelope, and the one over it is refused with `plan_invalid{reason: task_ref}`. Every offered call carries the request's `task_ref`,
````

### 1.57.8 Q3-5 refused inference

Was:

````text
a window whose inference never starts;
````

Now:

````text
a window whose inference never starts, and one whose query is refused for its embedding tokens before it runs;
````

### 1.57.9 Q3-5 oracle

Was:

````text
a window whose inference never started counts no internal tokens;
````

Now:

````text
a window whose inference never started, the token refusal included, counts no internal tokens;
````

### 1.57.10 C-10.3-21

Was:

````text
| C-10.3-20 | Every next call a `search` answer offers carries the request's `task_ref` | Q3-2, Q3-3 | covered | D4 0.54 |

````

Now:

````text
| C-10.3-20 | Every next call a `search` answer offers carries the request's `task_ref` | Q3-2, Q3-3 | covered | D4 0.54 |
| C-10.3-21 | A `search` request's `task_ref` is at most 32 reference tokens, refused beyond with `plan_invalid{reason: task_ref}`; at the bound the recovery call fits the envelope | Q3-2 | covered | D4 0.55 |

````

### 1.57.11 C-10.10-20

Was:

````text
| C-10.10-19 | `content_parts` names the content texts whenever any are sent; a refusal carries no structure fields | Q3-1 | covered | D4 0.54 |

````

Now:

````text
| C-10.10-19 | `content_parts` names the content texts whenever any are sent; a refusal carries no structure fields | Q3-1 | covered | D4 0.54 |
| C-10.10-20 | The recovery chooses its call for the one-item page's `G_ref` plus the re-issue margin | Q3-2 | covered | D4 0.55 (R-36) |

````

### 1.57.12 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 709, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 771.
````

Now:

````text
Counts, computed from the rows below: covered 711, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 773.
````
