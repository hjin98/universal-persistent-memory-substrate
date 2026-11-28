# UPMS D4 Specification, Change Map (Candidate 0.54 → 0.55)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.55 repairs Astra's independent round five (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_5_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54.md` | `5d96a60793650ffde6d78aa37b1d9a4580bbdc7bea6f7bf61e4c8d792e997a3f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55.md` | `ef2bb4a215a57d6dedc9cca11d2d2e768c966efe566619e79dfe6d63a686ba6e` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR5-01 | A `search` request's `task_ref` is at most 32 reference tokens (§10.3 step 9, §22) |
| F-I11AR5-01 | The recovery allows a margin for the re-issued page (§10.10, §22, R-36) |
| F-I11AR5-02 | The implementation's; R-27 already states the rule |
| F-I11AR5-03 | The evidence's (evidence 1.57) |

## Edits

### 0.55.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.54

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.55

````

### 0.55.2 kind: revision 0.55

Was:

````text
It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.56. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54_Change_History.md`;
````

Now:

````text
**Revision 0.55** repairs Astra's independent round five (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_5_Astra_Review.md`, NO-PASS): a `search` request's `task_ref` is bounded in reference tokens, so every next call fits the envelope (SC-I11AR5-01); the recovery allows a margin for the re-issued page (F-I11AR5-01, reading R-36). It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.57. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55_Change_History.md`;
````

### 0.55.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57.md` (the acceptance evidence)
````

### 0.55.4 §10.3 step 9 task bound

Was:

````text
allowance (F-I11AR4-01).

````

Now:

````text
allowance (F-I11AR4-01). So a `search` request's `task_ref` is at most 32 reference tokens (**initial default**) as well as at most 128 characters; a longer one is refused with `plan_invalid{reason: task_ref}`. Every next call carries it inside the 256-token envelope, and a reference bounded only in characters could push the call out (SC-I11AR5-01).

````

### 0.55.5 §10.10 margin

Was:

````text
  - The bounds are judged together, the remaining task allowance first. Where it cannot hold the one-item page's `C_ref + G_ref`, the call is the owner's escalation of §10.6, whatever else keeps the page out:
````

Now:

````text
  - The re-issued page is assembled again, and the opaque tokens in its structure are issued again with varying sizes. So the call is chosen for the one-item page's `G_ref` plus a **margin** of 5% of it and 32 reference tokens (**initial default**, reading R-36). A follow-up that still does not fit answers with its own recovery.
  - The bounds are judged together, the remaining task allowance first. Where it cannot hold the one-item page's `C_ref + G_ref` plus the margin, the call is the owner's escalation of §10.6, whatever else keeps the page out:
````

### 0.55.6 §22 rows

Was:

````text
| Builds of one response | At most 4: the first and up to three after an item failed its release check | §10.3 step 7, §13.1 |

````

Now:

````text
| Builds of one response | At most 4: the first and up to three after an item failed its release check | §10.3 step 7, §13.1 |
| `task_ref` of a `search` request | At most 32 reference tokens and 128 characters | §10.3 step 9 |
| Re-issue margin | 5% of the one-item page's `G_ref`, plus 32 reference tokens | §10.10 |

````

### 0.55.7 §24 R-36

Was:

````text

| R-35 |
````

Now:

````text

| R-36 | The recovery predicts the re-issued page from the measured one, with a margin for the opaque tokens issued again; a follow-up that still does not fit answers with its own recovery | F-I11AR5-01 observed a re-issued page 24 reference tokens larger than the measured one (1.3%) under an unchanged allowance | An exact prediction of the re-issued page, or opaque tokens of fixed reference-token size |
| R-35 |
````
