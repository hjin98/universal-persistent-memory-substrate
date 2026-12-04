# UPMS Retrieval Method, Change Map (Candidate 1.16 → 1.17)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.17 repairs SC-D207-01 (`UPMS_D207_Package_Independent_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_16.md` | `963a4d8843caedd435b357f358e94dcb6a33081beae86661c100c349768ae9ae` |
| `UPMS_Retrieval_Method_D2_Candidate_1_17.md` | `e7e604308e9da67c99a07724af354b226206b7bcf2a6c54217bb55c383ded825` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D207-01 | §10.8: outcomes, reported set, endpoints, precision |
| Population and claim limits | §10.8: order, independence, repeated attempts |
| F-D207-03 (last part) | §10.6 |

## Edits

### 1.17.1 title

Was:

````text
Candidate 1.16

````

Now:

````text
Candidate 1.17

````

### 1.17.2 kind

Was:

````text
first candidate, revision 1.16.
````

Now:

````text
first candidate, revision 1.17.
````

### 1.17.3 kind: revision 1.17

Was:

````text
(`UPMS_Retrieval_Method_D2_Candidate_1_16_Change_History.md`).

````

Now:

````text
(`UPMS_Retrieval_Method_D2_Candidate_1_16_Change_History.md`); revision 1.17 completes §10.8's outcomes and reported set, its order and its repeated attempts, after Astra's review (`UPMS_D207_Package_Independent_Astra_Review.md`, SC-D207-01) (`UPMS_Retrieval_Method_D2_Candidate_1_17_Change_History.md`).

````

### 1.17.4 §10.6 the evaluation's size

Was:

````text
Core §15.2's 100 held-out episodes,
````

Now:

````text
Core §15.2's held-out episodes (200 since D-207),
````

### 1.17.5 §10.8 quantities

Was:

````text
`m` is a margin. `X_i = (1 − D_i)/2` and `μ0 = (1 − m)/2` lie in [0, 1].
````

Now:

````text
`m` is a margin with `−1 < m < 1`. `X_i = (1 − D_i)/2` lies in [0, 1] and `μ0 = (1 − m)/2` in (0, 1).
````

### 1.17.6 §10.8 order and independence

Was:

````text
**Population and assumption.** The units are drawn independently from one frozen generator, in an order fixed before any system runs. Under the hypothesis to be rejected, `E[D] ≥ m`, so `E[X_i | X_1, …, X_{i−1}] ≤ μ0`.

````

Now:

````text
**Population and assumption.** The units are drawn independently from one frozen generator and tested **in the order they were drawn**, which is never sorted or chosen by anything about the units. A unit includes running and scoring both systems on it: nothing carries over from one unit to the next (memory, adaptation, judge state). A claim holds for that generator. Units whose independence is not established, such as sessions of one continuing project, give descriptive results only. Under the hypothesis to be rejected, `E[D] ≥ m`, so `E[X_i | X_1, …, X_{i−1}] ≤ μ0`.

````

### 1.17.7 §10.8 the interval (SC-D207-01)

Was:

````text
**Interval.** The 95% interval reported with a result holds the margins that neither this test nor its mirror image (`D` replaced by `−D`) rejects at `α = 0.025`. "The interval excludes zero" and "the test at `m = 0` rejects" are then the same statement.

````

Now:

````text
**Outcomes of a condition "`E[D]` is below `m`".** Let `R(D, m)` say that the test above rejects, and let `R(−D, −m)` be its mirror, which shows `E[D] > m`. The condition is **shown** when only the first rejects, **refuted** when only the second does, and **inconclusive** when neither or both do. Both can reject in one sequence, since each keeps its maximum; that is then an unreliable sample, not a result.

**Reported set.** The 95% confidence set is every margin `m` that neither `R(D, m)` nor `R(−D, −m)` rejects at `α = 0.025`, on a grid of 0.1 percentage points. It is reported as the smallest interval that holds it, widened by one grid step at each end. That interval is descriptive: conditions are decided by the tests, never by its endpoints.

````

### 1.17.8 §10.8 repeated attempts

Was:

````text
**Several conditions.** A gate that requires every one of several conditions, each tested at `α`, passes with probability at most `α` whenever any one of them is false. So no correction is applied. Conditions may share units.

````

Now:

````text
**Several conditions.** A gate that requires every one of several conditions, each tested at `α`, passes with probability at most `α` whenever any one of them is false. So no correction is applied. Conditions may share units. This bounds false passes only: it does not bound how often some condition is wrongly called refuted, and it is no joint coverage of the reported sets.

**Repeated attempts.** Attempt `s` of a study, under any variant, plan or name, uses fresh held-out units and the level `α_s` of §10.6's lineage (2.5%, 1.25%, 0.625%, …), so that all attempts together falsely pass at most 5% of the time. An attempt's sample is never enlarged. The comparative study and the bench are separate lineages.

````

### 1.17.9 §10.8 precision

Was:

````text
**Precision.** Differences and sums are exact fractions; `K` is accumulated as a sum of logarithms in double precision, and a value within 1e−9 of the threshold counts as below it.

````

Now:

````text
**Precision.** Differences and sums are exact fractions. `log K` is accumulated in double precision, and a maximum of `log K` less than `log(1/α) + 10⁻⁹` does not reject.

````
