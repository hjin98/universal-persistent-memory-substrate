# UPMS Retrieval Bench Plan, Change Map (Candidate 1.3 → 1.4)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.4 repairs F-D205-07's bench part. No factor, criterion or data rule changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_3.md` | `6295d75a0c346a7653c38c88983702a38ddc108875ef59ad90087c43075e372b` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_4.md` | `09c3305d18c85d29cf22619dc4bfb11c1c2bddaec64fc5cbf04c129742b753b5` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-D205-04, F-D205-07 | §1, §2 |

## Edits

### BP.1 title

Was:

````text
Candidate 1.3

````

Now:

````text
Candidate 1.4

````

### BP.2 kind

Was:

````text
Change maps: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` to `UPMS_Retrieval_Bench_Plan_Candidate_1_3_Change_History.md`.
````

Now:

````text
Revision 1.4 names D4 0.71's contracts throughout (F-D205-07 of `UPMS_D205_Package_Independent_Astra_Review.md`). Change maps: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` to `UPMS_Retrieval_Bench_Plan_Candidate_1_4_Change_History.md`.
````

### BP.3 bound D4

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72.md`
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73.md`
````

### BP.4 §1

Was:

````text
D4 0.40 specifies two embedding versions,
````

Now:

````text
D4 specifies two embedding versions,
````

### BP.5 §1 fixed

Was:

````text
for every configuration, D4 0.40's page rule
````

Now:

````text
for every configuration, D4 0.71's page rule
````

### BP.6 §2 not specified

Was:

````text
are not specified in D4 0.40:
````

Now:

````text
are not specified in D4:
````

### BP.7 C0

Was:

````text
C0: version 1's windows (at most 256 tokens, overlapping by the fewest whole characters that cover at least 32 tokens, within a span).
````

Now:

````text
C0: version 1's windows (D4 §9.7 item 3, within a span).
````
