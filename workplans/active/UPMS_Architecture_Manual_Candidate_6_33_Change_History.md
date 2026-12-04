# UPMS Architecture Manual, Change History A.43 (Candidate 6.32 → 6.33)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.33 states owner decision D-207 (`UPMS_Owner_Decision_Study_Rule_2026-12-03.md`). The annexes are unchanged. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_32.md` | `85729d1af6f070818da1cd30c2b1948849b94bbe4bd41448867de65a8551b7bb` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33.md` | `55ff830ad5f92037235b87314643da9407dc624df0265eff21c51f1b796ee589` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-207 | §15.2 |

## Edits

### A.43.1 title

Was:

````text
(Review Candidate 6.32)

````

Now:

````text
(Review Candidate 6.33)

````

### A.43.2 status

Was:

````text
review candidate 6.32; not accepted-current and not implementation-qualified.** Core 6.30 with retrieval-and-scale annex 6.28 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md`).
````

Now:

````text
review candidate 6.33; not accepted-current and not implementation-qualified.** Core 6.32 with retrieval-and-scale annex 6.32 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D205_Package_2026-12-03.md`).
````

### A.43.3 revision 6.33

Was:

````text
Its edits are in change history A.42 (`UPMS_Architecture_Manual_Candidate_6_32_Change_History.md`). The review package
````

Now:

````text
Its edits are in change history A.42 (`UPMS_Architecture_Manual_Candidate_6_32_Change_History.md`). **Revision 6.33** sets the initial evaluation's size and its regression condition (§15.2; D-207, `UPMS_Owner_Decision_Study_Rule_2026-12-03.md`). Its edits are in change history A.43 (`UPMS_Architecture_Manual_Candidate_6_33_Change_History.md`). The review package
````

### A.43.4 §15.2 size

Was:

````text
Initial evaluation: 200 synthetic continuing-project episodes, 100 for development and 100 held out, with at least 10 held-out episodes in each of
````

Now:

````text
Initial evaluation: 300 synthetic continuing-project episodes, 100 for development and 200 held out, with at least 30 held-out episodes in each of
````

### A.43.5 §15.2 regression condition

Was:

````text
and material task-success regressions exceed neither the preregistered 5-percentage-point margin nor its uncertainty bound.
````

Now:

````text
and task success is shown, at the same confidence, to be at most 5 percentage points worse than each baseline overall and at most 20 in any category (D-207).
````
