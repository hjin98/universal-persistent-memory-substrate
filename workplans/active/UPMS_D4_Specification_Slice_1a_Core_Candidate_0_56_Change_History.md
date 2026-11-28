# UPMS D4 Specification, Change Map (Candidate 0.55 → 0.56)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.56 repairs Astra's independent round six (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_6_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55.md` | `ef2bb4a215a57d6dedc9cca11d2d2e768c966efe566619e79dfe6d63a686ba6e` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_56.md` | `43a261039503db9b76bd7b690d626d6ad2963427cc775420c20d24cddf970810` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR6-01 | The task reference is bounded by its JSON string, escapes included (§10.3 step 9, §22, R-37) |
| F-I11AR6-02 | The bound applies to every agent operation, `expand` included |
| F-I11AR6-01 | The evidence's (evidence 1.58) |

## Edits

### 0.56.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.55

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.56

````

### 0.56.2 kind: revision 0.56

Was:

````text
It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.57. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55_Change_History.md`;
````

Now:

````text
**Revision 0.56** repairs Astra's independent round six (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_6_Astra_Review.md`, NO-PASS): every agent operation bounds its `task_ref` by its JSON string as the envelope renders it, escapes included (SC-I11AR6-01, F-I11AR6-02, reading R-37). It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.58. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_56_Change_History.md`;
````

### 0.56.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_58.md` (the acceptance evidence)
````

### 0.56.4 §10.3 step 9 task bound

Was:

````text
So a `search` request's `task_ref` is at most 32 reference tokens (**initial default**) as well as at most 128 characters; a longer one is refused with `plan_invalid{reason: task_ref}`. Every next call carries it inside the 256-token envelope, and a reference bounded only in characters could push the call out (SC-I11AR5-01).
````

Now:

````text
So every agent operation bounds its `task_ref` (§10.6) by its JSON string as the envelope renders it: at most 32 reference tokens (**initial default**), escapes included, as well as at most 128 characters. A longer one is refused with `plan_invalid{reason: task_ref}` before the operation runs. Every next call carries the reference inside the 256-token envelope, and a reference bounded in characters, or counted unescaped, could push the call out (SC-I11AR5-01, SC-I11AR6-01, F-I11AR6-02; reading R-37).
````

### 0.56.5 §22 task row

Was:

````text
| `task_ref` of a `search` request | At most 32 reference tokens and 128 characters | §10.3 step 9 |

````

Now:

````text
| `task_ref` of an agent operation | Its JSON string at most 32 reference tokens, and at most 128 characters | §10.3 step 9, §10.6 |

````

### 0.56.6 §24 R-37

Was:

````text

| R-36 |
````

Now:

````text

| R-37 | With its task reference at the bound, a recovery envelope fits the 256-token envelope: its other fields are fixed (keys, class and operation names) or bounded (identifiers of fixed length, counts and sizes of at most ten digits) | SC-I11AR6-01 asks the fit over the whole domain. Astra measured 198 reference tokens for a `search` recovery with a 32-token reference | A new field in a recovery envelope, a longer identifier format, or a recovery that carries more than one reference |
| R-36 |
````
