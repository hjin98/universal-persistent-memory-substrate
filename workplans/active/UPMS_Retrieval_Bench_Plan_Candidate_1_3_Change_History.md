# UPMS Retrieval Bench Plan, Change Map (Candidate 1.2 → 1.3)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.3 follows D4 0.70 (owner decision D-205, `UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`). No factor, level, criterion or data rule changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_3.md` | `6295d75a0c346a7653c38c88983702a38ddc108875ef59ad90087c43075e372b` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-205 B17 (SC-I10B-03) | Factor C, level C0 |

## Edits

### BP.1 title

Was:

````text
# UPMS Retrieval Bench Plan, Candidate 1.2

````

Now:

````text
# UPMS Retrieval Bench Plan, Candidate 1.3

````

### BP.2 kind

Was:

````text
Change maps: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md`, `UPMS_Retrieval_Bench_Plan_Candidate_1_2_Change_History.md`.
````

Now:

````text
Revision 1.3 states the overlap of version 1's windows as D4 0.70 does and names the current bound texts (owner decision D-205). Change maps: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` to `UPMS_Retrieval_Bench_Plan_Candidate_1_3_Change_History.md`.
````

### BP.3 date

Was:

````text
**Date:** 9 November 2026

````

Now:

````text
**Date:** 3 December 2026

````

### BP.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` ("evidence §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_47.md`.

````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72.md` ("evidence §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_60.md`.

````

### BP.5 C0 overlap (B17)

Was:

````text
C0: version 1's windows (256 tokens, 32 overlap, within a span).
````

Now:

````text
C0: version 1's windows (at most 256 tokens, overlapping by the fewest whole characters that cover at least 32 tokens, within a span).
````
