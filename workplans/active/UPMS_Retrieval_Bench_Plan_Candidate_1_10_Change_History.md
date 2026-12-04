# UPMS Retrieval Bench Plan, Change Map (Candidate 1.9 → 1.10)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.10 repairs F-D207-R2-01's bench part (`UPMS_D207_Package_Independent_2_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_9.md` | `aa9e7a3c7815970c1f3d35f315a09dc64293973b94cb19745e1559bebf1be7e8` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_10.md` | `ce133b97d41969c5d74a8ed496d8f457ad1829174cfd250497d55bb8742956a4` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-D207-R2-01 | §5 |

## Edits

### BP.1 title

Was:

````text
Candidate 1.9

````

Now:

````text
Candidate 1.10

````

### BP.2 kind

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` to `UPMS_Retrieval_Bench_Plan_Candidate_1_9_Change_History.md`.
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` to `UPMS_Retrieval_Bench_Plan_Candidate_1_10_Change_History.md`.
````

### BP.3 §5 item 2: the attempt (F-D207-R2-01)

Was:

````text
2. **Freeze.** Before the held-out run, one record names the complete challenger configuration and the complete incumbent configuration (every factor's level, every model, tokenizer and data identity), `δ`, the language limit, the latency limits, the seeds and the variant counts (D2 §10.6; evidence §6.5's discipline).

````

Now:

````text
2. **Freeze.** Before the held-out run, one record names the complete challenger configuration and the complete incumbent configuration (every factor's level, every model, tokenizer and data identity), `δ`, the language limit, the latency limits, the seeds, the attempt's number in the bench's lineage with its level `α_s` (D2 §10.8), and the variant counts (D2 §10.6; evidence §6.5's discipline).

````

### BP.4 §5 item 3: the level (F-D207-R2-01)

Was:

````text
at `α = 0.025` per condition.
````

Now:

````text
at the attempt's level `α_s` per condition (2.5% for the first).
````
