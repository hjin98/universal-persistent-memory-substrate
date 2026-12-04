# UPMS Retrieval Bench Plan, Change Map (Candidate 1.7 → 1.8)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.8 follows D2 1.16 §10.8 (D-207). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_7.md` | `d70976ea2ac14cb24513ed1eae7e66658770d1f5b6a05086d2e04b3cf6a7bc60` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_8.md` | `6f0911faf232f4078423b543e0154ee34775f685a16f2c0eaef9ffede4f09f3f` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-207, SC-D205-R3-01 | §5 |

## Edits

### BP.1 title

Was:

````text
Candidate 1.7

````

Now:

````text
Candidate 1.8

````

### BP.2 kind

Was:

````text
(F-D205-R4-01 of `UPMS_D205_Package_Independent_4_Astra_Review.md`). Change maps: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` to `UPMS_Retrieval_Bench_Plan_Candidate_1_7_Change_History.md`.
````

Now:

````text
(F-D205-R4-01 of `UPMS_D205_Package_Independent_4_Astra_Review.md`). Revision 1.8 decides by D2 §10.8's test and makes the margins and unit numbers the owner's, from development data (D-207). Change maps: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` to `UPMS_Retrieval_Bench_Plan_Candidate_1_8_Change_History.md`.
````

### BP.3 §5 margins first

Was:

````text
**Items 2 to 5 are suspended** while evidence §6.6's question about the interval method is open (SC-D205-R3-01): no challenger is frozen, no held-out set is used, and no adoption record is written. Item 1's development selection may run, and its results support no adoption. The items resume only with the reviewed and ratified revision that settles the question for this bench too.

````

Now:

````text
**Before item 2,** the owner sets `δ`, the language limit and the number of held-out units, from D2 §10.8's planning calculation on this bench's development data. The values below are the author's earlier proposals, and they may need more units than the bench can afford.

````

### BP.4 §5 item 3

Was:

````text
3. **Held-out confirmation**, once, on a fresh held-out set: the frozen challenger against the incumbent. The statistic is the paired difference of unit `R1`, challenger minus incumbent, averaged over units, with a 95% bias-corrected and accelerated bootstrap interval that resamples **units**, each with all of its queries (10,000 resamples, fixed seed). The challenger is adopted only if the interval's lower end exceeds `δ`, no language's upper bound of incumbent minus challenger exceeds 3 points, and the latency limits hold. The result is **inconclusive**, and the incumbent stays, if every paired difference is zero, if the interval cannot be computed, or if fewer than the frozen minimum of independent units have a relevant span.

````

Now:

````text
3. **Held-out confirmation**, once, on a fresh held-out set: the frozen challenger against the incumbent. The statistic is the paired difference of unit `R1`, challenger minus incumbent, averaged over units, decided by D2 §10.8's test over units, each with all of its queries, at `α = 0.025` per condition. The challenger is adopted only if the test shows that the mean difference exceeds `δ`, and, for each language, that incumbent minus challenger is below the language limit, and the latency limits hold. The result is **inconclusive**, and the incumbent stays, if any of these is not shown, or if fewer than the frozen minimum of independent units have a relevant span.

````
