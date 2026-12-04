# UPMS Retrieval Method, Change Map (Candidate 1.17 → 1.18)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.18 repairs SC-D207-01 (`UPMS_D207_Package_Independent_2_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_17.md` | `e7e604308e9da67c99a07724af354b226206b7bcf2a6c54217bb55c383ded825` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D207-01 | §10.8 |

## Edits

### 1.18.1 title

Was:

````text
Candidate 1.17

````

Now:

````text
Candidate 1.18

````

### 1.18.2 kind

Was:

````text
first candidate, revision 1.17.
````

Now:

````text
first candidate, revision 1.18.
````

### 1.18.3 kind: revision 1.18

Was:

````text
(`UPMS_Retrieval_Method_D2_Candidate_1_17_Change_History.md`).

````

Now:

````text
(`UPMS_Retrieval_Method_D2_Candidate_1_17_Change_History.md`); revision 1.18 withdraws §10.8's reported interval (`UPMS_D207_Package_Independent_2_Astra_Review.md`, SC-D207-01) (`UPMS_Retrieval_Method_D2_Candidate_1_18_Change_History.md`).

````

### 1.18.4 acceptance route

Was:

````text
together with core candidate 6.33, which this revision is bound with;
````

Now:

````text
together with core candidate 6.34, which this revision is bound with;
````

### 1.18.5 §10.8 the report (SC-D207-01)

Was:

````text
**Reported set.** The 95% confidence set is every margin `m` that neither `R(D, m)` nor `R(−D, −m)` rejects at `α = 0.025`, on a grid of 0.1 percentage points. It is reported as the smallest interval that holds it, widened by one grid step at each end. That interval is descriptive: conditions are decided by the tests, never by its endpoints.

````

Now:

````text
**What is reported:** the observed mean difference, each condition's outcome, and `max log K` of both tests against their threshold. No interval is reported: a set obtained by inverting these tests on a grid carries no coverage, and no decision needs one. "At its 95% level" (core §15.2) means that the test at margin 0 shows the improvement at the attempt's level, 2.5% on one side for the first attempt.

````

### 1.18.6 §10.8 realized record

Was:

````text
each condition's decision and interval,
````

Now:

````text
each condition's decision,
````
