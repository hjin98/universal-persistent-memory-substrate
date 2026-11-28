# UPMS Evidence Specification, Change Map (Candidate 1.58 → 1.59)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.59 binds the evidence to D4 0.57 and repairs Astra's independent round seven (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_7_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_58.md` | `056319c65d866aef7f9bf6cc6ca4fd36bbb20a76165d2c8073b02bfa37e5d7f4` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_59.md` | `a39edbf2a03ebbebef803e273060198cfb113dba0d5ae50d3eb02a24dc452604` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR7-01 | C-10.3-21 narrowed to the tested calls; C-10.3-22 partial for the others |
| F-I11AR7-01 | C-10.3-22 names event `expand`'s, the overview's and `explain_access`'s task-dropping calls |

## Edits

### 1.59.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.58

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.59

````

### 1.59.2 kind: revision 1.59

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_58_Change_History.md`;
````

Now:

````text
**Revision 1.59** is bound with D4 0.57 and repairs Astra's independent round seven (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_7_Astra_Review.md`): C-10.3-21 claims only the recovery calls it tests, and a partial row names the other operations' recovery defects.

Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_59_Change_History.md`;
````

### 1.59.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_56.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_57.md` ("D4 §n")
````

### 1.59.4 C-10.3-21

Was:

````text
| C-10.3-21 | Every agent operation's `task_ref` is at most 32 reference tokens as its JSON string, escapes included, refused beyond with `plan_invalid{reason: task_ref}`; at the bound a recovery call fits the envelope | Q3-2 | covered | D4 0.55; serialized and every operation for D4 0.56 |
````

Now:

````text
| C-10.3-21 | Every agent operation's `task_ref` is at most 32 reference tokens as its JSON string, escapes included, refused beyond with `plan_invalid{reason: task_ref}`; at the bound the recovery calls of `search` and of coordination-record `expand` fit the envelope with the reference | Q3-2 | covered | D4 0.55; serialized and every operation for D4 0.56; narrowed to the tested calls for D4 0.57 |
````

### 1.59.5 C-10.3-22

Was:

````text
| C-10.3-21 | Every agent operation's `task_ref` is at most 32 reference tokens as its JSON string, escapes included, refused beyond with `plan_invalid{reason: task_ref}`; at the bound the recovery calls of `search` and of coordination-record `expand` fit the envelope with the reference | Q3-2 | covered | D4 0.55; serialized and every operation for D4 0.56; narrowed to the tested calls for D4 0.57 |

````

Now:

````text
| C-10.3-21 | Every agent operation's `task_ref` is at most 32 reference tokens as its JSON string, escapes included, refused beyond with `plan_invalid{reason: task_ref}`; at the bound the recovery calls of `search` and of coordination-record `expand` fit the envelope with the reference | Q3-2 | covered | D4 0.55; serialized and every operation for D4 0.56; narrowed to the tested calls for D4 0.57 |
| C-10.3-22 | Other operations' recovery and continuation calls fit the envelope and keep the task reference: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access` |  | partial | D4 0.57 (R-37): known defects of those operations' realizations, routed to them (SC-I11AR7-01, F-I11AR7-01); no case discriminates their repair yet |

````

### 1.59.6 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 711, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 773.
````

Now:

````text
Counts, computed from the rows below: covered 711, later-slice 3, not-testable 22, owner-blocked 3, partial 4, structural 31, total 774.
````
