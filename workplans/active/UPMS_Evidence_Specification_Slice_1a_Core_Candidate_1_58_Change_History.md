# UPMS Evidence Specification, Change Map (Candidate 1.57 → 1.58)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.58 binds the evidence to D4 0.56 and repairs Astra's independent round six (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_6_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57.md` | `670a059248d00979472207b6602581b525e9c7e6923c38f61a7c0a3e520bdc13` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_58.md` | `056319c65d866aef7f9bf6cc6ca4fd36bbb20a76165d2c8073b02bfa37e5d7f4` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR6-01 | Q3-2's serialized-reference trajectories, escaped ones included; C-10.3-21 |
| F-I11AR6-01 | Q3-2's margin trajectory over a page of fixed sizes; C-10.10-20 |
| F-I11AR6-02 | Q3-2's `expand` trajectory |

## Edits

### 1.58.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.57

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.58

````

### 1.58.2 kind: revision 1.58

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57_Change_History.md`;
````

Now:

````text
**Revision 1.58** is bound with D4 0.56 and repairs Astra's independent round six (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_6_Astra_Review.md`): the task reference is tested as serialized, with escaped references and `expand`'s recovery, and the margin is tested over a page of fixed sizes (F-I11AR6-01).

Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_58_Change_History.md`;
````

### 1.58.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_56.md` ("D4 §n")
````

### 1.58.4 Q3-2 margin trajectory

Was:

````text
with the allowance between the page's `C_ref + G_ref` and that plus the re-issue margin;
````

Now:

````text
with the allowance between the page's `C_ref + G_ref` and that plus the re-issue margin, the page's sizes fixed by a test hook so the boundary is the recovery's own (at the margin, one below and one above);
````

### 1.58.5 Q3-2 task trajectory

Was:

````text
a `task_ref` of the densest text at its 32-token bound, and one over it |
````

Now:

````text
`task_ref`s at their bound counted as serialized, of dense text, of quotes and of control characters, and ones over it; an `expand` of a coordination record over its limit with such references |
````

### 1.58.6 Q3-2 task oracle

Was:

````text
the `task_ref` at its bound keeps the recovery call in the envelope, and the one over it is refused with `plan_invalid{reason: task_ref}`.
````

Now:

````text
each `task_ref` at its bound keeps the recovery call, `search`'s and `expand`'s, in the envelope with the reference, and each over it is refused with `plan_invalid{reason: task_ref}` before the operation runs.
````

### 1.58.7 C-10.3-21

Was:

````text
| C-10.3-21 | A `search` request's `task_ref` is at most 32 reference tokens, refused beyond with `plan_invalid{reason: task_ref}`; at the bound the recovery call fits the envelope | Q3-2 | covered | D4 0.55 |
````

Now:

````text
| C-10.3-21 | Every agent operation's `task_ref` is at most 32 reference tokens as its JSON string, escapes included, refused beyond with `plan_invalid{reason: task_ref}`; at the bound a recovery call fits the envelope | Q3-2 | covered | D4 0.55; serialized and every operation for D4 0.56 |
````

### 1.58.8 C-10.10-20

Was:

````text
| C-10.10-20 | The recovery chooses its call for the one-item page's `G_ref` plus the re-issue margin | Q3-2 | covered | D4 0.55 (R-36) |
````

Now:

````text
| C-10.10-20 | The recovery chooses its call for the one-item page's `G_ref` plus the re-issue margin | Q3-2 | covered | D4 0.55 (R-36); a fixed-size page for 1.58 (F-I11AR6-01) |
````
