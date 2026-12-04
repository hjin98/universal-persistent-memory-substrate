# UPMS Evidence Specification, Change Map (Candidate 1.78 → 1.79)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.79 is bound with D4 0.77 and repairs Astra's round two (`UPMS_D207_Package_Independent_2_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_78.md` | `5ff81fca8cce4b08e54e35c4dd87be6557e67871bdee8a6ef03e9731c71ef637` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D207-01, F-D207-R2-01 | §6.1, §6.5, §6.6 |

## Edits

### 1.79.1 title

Was:

````text
Slice 1a-core, Candidate 1.78

````

Now:

````text
Slice 1a-core, Candidate 1.79

````

### 1.79.2 revision 1.79 note

Was:

````text
F-D207-01 to -05 and §6.6's outcomes (SC-D207-01). Appendix B's counts are unchanged.

Change maps:
````

Now:

````text
F-D207-01 to -05 and §6.6's outcomes (SC-D207-01). Appendix B's counts are unchanged.

**Revision 1.79** is bound with D4 0.77 and repairs Astra's round two (`UPMS_D207_Package_Independent_2_Astra_Review.md`): the attempt's level everywhere (F-D207-R2-01), and the improvement condition by the test instead of an interval (SC-D207-01). Appendix B's counts are unchanged.

Change maps:
````

### 1.79.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_78_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79_Change_History.md`; for 1.55
````

### 1.79.4 bound with

Was:

````text
Candidate_0_76.md` ("D4 §n")
````

Now:

````text
Candidate_0_77.md` ("D4 §n")
````

### 1.79.5 bench plan, opening

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_9.md` is part
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_10.md` is part
````

### 1.79.6 bench plan, §6.10

Was:

````text
by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_9.md`,
````

Now:

````text
by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_10.md`,
````

### 1.79.7 §6.1 gate rule

Was:

````text
improves with a paired 95% interval excluding zero,
````

Now:

````text
improves, as the paired test of D2 §10.8 shows at its 95% level,
````

### 1.79.8 §6.6 the level

Was:

````text
Every condition is decided by D2 §10.8's test at `α = 0.025`, over episodes in the order they were drawn:
````

Now:

````text
Every condition is decided by D2 §10.8's test at the attempt's level `α_s` (2.5% for the first attempt, then 1.25%, 0.625%, …), over episodes in the order they were drawn:
````

### 1.79.9 §6.6 report

Was:

````text
is within the owner's limit, and is reported with its set.
````

Now:

````text
is within the owner's limit, and the observed difference is reported.
````

### 1.79.10 §6.5 the attempt

Was:

````text
After §6.6's validation, and before the first qualification attempt, one record names: the D4 and evidence specification revisions, the profile revision, the build hashes, the configuration revision, the generator versions and seeds, the rubric, the judge, the owner's values, the attempt schedule, the declared class sets and claims (including any per-language claim), and the populations and sizes. A later change is a new plan in the same lineage (D2 §10.6).

````

Now:

````text
After §6.6's validation, and before the first qualification attempt, one record names: the D4 and evidence specification revisions, the profile revision, the build hashes, the configuration revision, the generator versions and seeds, the rubric, the judge, the owner's values, the study's lineage, this attempt's number and level, the attempt schedule, the declared class sets and claims (including any per-language claim), and the populations and sizes. A later change is a new plan in the same lineage (D2 §10.6).

````
