# UPMS Retrieval Method, Change Map (Candidate 1.15 → 1.16)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.16 adds §10.8 for owner decision D-207 (`UPMS_Owner_Decision_Study_Rule_2026-12-03.md`). §10.6's binomial procedure is unchanged. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` |
| `UPMS_Retrieval_Method_D2_Candidate_1_16.md` | `963a4d8843caedd435b357f358e94dcb6a33081beae86661c100c349768ae9ae` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D205-R3-01, D-207 | §10.8 |

## Edits

### 1.16.1 title

Was:

````text
# UPMS Retrieval Method: D2 Candidate 1.15

````

Now:

````text
# UPMS Retrieval Method: D2 Candidate 1.16

````

### 1.16.2 kind

Was:

````text
first candidate, revision 1.15.
````

Now:

````text
first candidate, revision 1.16.
````

### 1.16.3 kind: revision 1.16

Was:

````text
(`UPMS_Retrieval_Method_D2_Candidate_1_15_Change_History.md`).

````

Now:

````text
(`UPMS_Retrieval_Method_D2_Candidate_1_15_Change_History.md`); revision 1.16 adds §10.8, the test for paired differences that the comparative evaluation and the retrieval bench use (SC-D205-R3-01; owner decision D-207, `UPMS_Owner_Decision_Study_Rule_2026-12-03.md`) (`UPMS_Retrieval_Method_D2_Candidate_1_16_Change_History.md`).

````

### 1.16.4 status

Was:

````text
PROPOSED revision of the accepted-current D2 1.14 (`UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md`). Not accepted, not ratified; D2 1.14 governs until
````

Now:

````text
PROPOSED revision of the accepted-current D2 1.15 (`UPMS_Owner_Ratification_D205_Package_2026-12-03.md`). Not accepted, not ratified; D2 1.15 governs until
````

### 1.16.5 acceptance route

Was:

````text
reviewed against the accepted-current D1 1.22 and core 6.30, together with core candidate 6.31 and its retrieval annex, which this revision is bound with;
````

Now:

````text
reviewed against the accepted-current D1 1.22 and core 6.32 with its annexes, together with core candidate 6.33, which this revision is bound with;
````

### 1.16.6 §10.8 the paired test

Was:

````text
---

## 11. Footprint and rebuild estimates

````

Now:

````text
### 10.8 Deciding on paired differences (SC-D205-R3-01, D-207)

**Use.** The comparative evaluation (core §15.2) and the retrieval bench decide on the mean of paired differences between two systems over independent units. Such a difference lies in [−1, 1], is often zero, and may hold rare large losses, so a bootstrap interval cannot certify a bound at the sizes used (SC-D205-R3-01). This section's test can, at any size and for any distribution of the differences.

**Quantities.** Unit `i` of `n` gives the difference `D_i ∈ [−1, 1]` of two systems' scores, computed as an exact fraction. `m` is a margin. `X_i = (1 − D_i)/2` and `μ0 = (1 − m)/2` lie in [0, 1].

**Population and assumption.** The units are drawn independently from one frozen generator, in an order fixed before any system runs. Under the hypothesis to be rejected, `E[D] ≥ m`, so `E[X_i | X_1, …, X_{i−1}] ≤ μ0`.

**Test of `E[D] ≥ m` at level `α`.** Start with `K_0 = 1`. For `i = 1, …, n`:

```text
a_i = (1/2 + Σ_{j<i} X_j) / i                                   the mean seen so far, with one prior value 1/2
b_i = (1/4 + Σ_{j<i} (X_j − a_{j+1})²) / i                      the variance seen so far, with one prior value 1/4
λ_i = min( 3/(4 μ0), max(0, (a_i − μ0) / (b_i + (a_i − μ0)²)) )   the stake, from earlier units only
K_i = K_{i−1} · (1 + λ_i (X_i − μ0))
```

The hypothesis is rejected, which **shows `E[D] < m`**, when `max_i K_i ≥ 1/α`. Otherwise the result is **inconclusive**, never a pass.

**Why it is valid.** Each factor is at least `1 − 3/4 > 0`, and `λ_i` depends on earlier units only. Under the hypothesis, the expected factor is therefore at most 1, so `K` is a nonnegative supermartingale from 1, and it ever reaches `1/α` with probability at most `α` (Ville's inequality). No assumption is made about the shape of `D`. This is the betting test of Waudby-Smith and Ramdas (arXiv:2010.09686), with the stake above; another stake computed from earlier units only would be valid too, with other power, but a stake is frozen with the study.

**Interval.** The 95% interval reported with a result holds the margins that neither this test nor its mirror image (`D` replaced by `−D`) rejects at `α = 0.025`. "The interval excludes zero" and "the test at `m = 0` rejects" are then the same statement.

**Several conditions.** A gate that requires every one of several conditions, each tested at `α`, passes with probability at most `α` whenever any one of them is false. So no correction is applied. Conditions may share units.

**Precision.** Differences and sums are exact fractions; `K` is accumulated as a sum of logarithms in double precision, and a value within 1e−9 of the threshold counts as below it.

**Size.** The test needs many units where the systems are close. The planning calculation states, from development data, the chance that the frozen rule passes at the advantages the owner names, at the planned size. It runs before the freeze, and its result never changes a decision after held-out data is used.

**Realized record (O1).** Material: each unit's two scores and difference, the order, `K_i` and `λ_i` per condition, each condition's decision and interval, and the planning calculation's inputs and results. Reader: the owner and the reviewer of a gate. Routine questions: which condition failed, by how much, and which units carry it. Product surfaces: none; these are study records.

---

## 11. Footprint and rebuild estimates

````
