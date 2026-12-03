# UPMS Retrieval Method, Change Map (Candidate 1.14 → 1.15)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.15 states one definition of `Δ` (owner decision D-205, `UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`). No formula, estimate or requirement changes. `W_delta` counts the spans a plan really scans. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-205 B1 (SC-I9-01) | §2 |

## Edits

### 1.15.1 title

Was:

````text
# UPMS Retrieval Method: D2 Candidate 1.14

````

Now:

````text
# UPMS Retrieval Method: D2 Candidate 1.15

````

### 1.15.2 kind

Was:

````text
first candidate, revision 1.14.
````

Now:

````text
first candidate, revision 1.15.
````

### 1.15.3 kind: revision 1.15

Was:

````text
(`UPMS_Retrieval_Method_D2_Candidate_1_14_Change_History.md`).

````

Now:

````text
(`UPMS_Retrieval_Method_D2_Candidate_1_14_Change_History.md`); revision 1.15 states one definition of the delta `Δ`, for owner decision D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`) (`UPMS_Retrieval_Method_D2_Candidate_1_15_Change_History.md`).

````

### 1.15.4 date

Was:

````text
**Date:** 28 November 2026

````

Now:

````text
**Date:** 3 December 2026

````

### 1.15.5 status

Was:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`). Not accepted, not ratified; D2 1.11 governs until
````

Now:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.14 (`UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md`). Not accepted, not ratified; D2 1.14 governs until
````

### 1.15.6 acceptance route

Was:

````text
reviewed against the accepted-current D1 1.22 and core 6.29 with retrieval annex 6.28, together with core candidate 6.30, which this revision needs;
````

Now:

````text
reviewed against the accepted-current D1 1.22 and core 6.30, together with core candidate 6.31 and its retrieval annex, which this revision is bound with;
````

### 1.15.7 §2 delta (B1)

Was:

````text
| `Δ` | Spans committed after the newest published watermark | spans |
````

Now:

````text
| `Δ` | Eligible spans that no used, published segment of the plan's own version covers: normally the newest, and any gap among older ones | spans |
````
