# UPMS Evidence Specification, Change Map (Candidate 1.75 → 1.76)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.76 is bound with D4 0.74 and repairs F-D205-R4-01 (`UPMS_D205_Package_Independent_4_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_75.md` | `1bf927019104afc8da92363fbcb2b717c5dac26ce4bb60193e70b6dee57b3ac8` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_76.md` | `113e83fd1e31259236171c15553bb638018ddb48f68fad028bbab6bebe574e2f` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-D205-R4-01 | §6.6, §6.10 |

## Edits

### 1.76.1 title

Was:

````text
Slice 1a-core, Candidate 1.75

````

Now:

````text
Slice 1a-core, Candidate 1.76

````

### 1.76.2 revision 1.76 note

Was:

````text
CH-1 pins leading white space (F-D205-R3-01). Appendix B's counts are unchanged.

Change maps:
````

Now:

````text
CH-1 pins leading white space (F-D205-R3-01). Appendix B's counts are unchanged.

**Revision 1.76** is bound with D4 0.74 and repairs F-D205-R4-01 of Astra's round four (`UPMS_D205_Package_Independent_4_Astra_Review.md`): the bar on the open interval method names the retrieval bench's freeze, confirmation and adoption. Appendix B's counts are unchanged.

Change maps:
````

### 1.76.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_75_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_76_Change_History.md`; for 1.55
````

### 1.76.4 bound with

Was:

````text
Candidate_0_73.md` ("D4 §n")
````

Now:

````text
Candidate_0_74.md` ("D4 §n")
````

### 1.76.5 bench plan

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_6.md` is part
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_7.md` is part
````

### 1.76.6 §6.6 the bar (F-D205-R4-01)

Was:

````text
So **no plan is frozen, and no qualifying measurement is made, under this method** until a reviewed revision, with D2 as its owner, replaces it and states
````

Now:

````text
The retrieval bench (§6.10) decides by the same construction. So **no plan is frozen, no held-out confirmation is run, no adoption record is written, and no qualifying measurement is made, under this method**, here or in the bench, until a reviewed and ratified revision, with D2 as its owner, replaces it or justifies its use there, with the owner's values, and states
````

### 1.76.7 §6.6 development use

Was:

````text
and every result of these programs is a development result.
````

Now:

````text
and every result of these programs and of the bench is a development result, which supports no claim and no adoption. Held-out data stays unused.
````

### 1.76.8 §6.10 the bar and the plan's name (F-D205-R4-01)

Was:

````text
are chosen by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md`, which is part of this specification.
````

Now:

````text
are chosen by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_7.md`, which is part of this specification. **While §6.6's question is open, only its development selection may run:** its freeze, held-out confirmation and adoption (its §5 items 2 to 5) are suspended.
````
