# UPMS Owner Questions, Set 7: The Retrieval Design, 9 November 2026

9 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority you delegated on 7 November (D-147) · owner questions, not decisions

## 1. Ratify D4 0.41 with evidence 1.43, including bench plan 1.2?

**What you are deciding.** Whether these texts replace D4 0.38 with evidence 1.40 as accepted-current, realizing D-154 and D-155. Bench plan 1.2 is part of evidence 1.43, as its §6.10.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` | `302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` | `1d519d117d9b133317445e12d624f101908430c992ee5ca4ff6b9575cb65651b` |
| `workplans/active/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |

**What changes.**
- **The calling agent may give its query in two forms.** `alternatives` feed the exact routes, for example the same terms in the other pilot language. `semantic_text` feeds the similarity route only.
- **A page carries at most five similarity proposals.** Exact items come first.
- **`expand` returns a chunk's enclosing section** when it fits in the response.
- **Two retrieval configurations are specified.**
  - Configuration 1 is D4 0.38's retrieval: fixed windows, the probe's prefix use, and the baseline order.
  - Configuration 2 is the new design: chunks cut along the text's structure; the model's proper prefixes; a header carrying the channel and heading path, with no person identity; rendering vectors; and the query-form guidance.
  - Reciprocal rank fusion is specified as ordering version 2.
- **Configuration 1 keeps serving.** Another configuration serves only after the bench shows it wins, first on development data and then on fresh held-out data, and you ratify that adoption record.

**Review.** Astra (OpenAI family, outside the Claude author family) reviewed the texts in three rounds:
- `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` (`88100df9…`): NO-PASS, with two Serious Challenges and seven blocking findings. Two of them mattered most: putting the speaker into the embedded header would have made authorship a ranking input, against D1 F-39; and the first bench let the new design in without a win.
- `UPMS_D4_0_40_Retrieval_Repairs_Astra_Review.md` (`7b8400b3…`): NO-PASS, on two remaining bench defects.
- `UPMS_D4_0_41_Bench_Repairs_Astra_Review.md` (`de2c5b92…`): **PASS for D4 0.41 with evidence 1.43, profile 0.47 and bench plan 1.2 as the successors of D4 0.38 with evidence 1.40 and profile 0.44.** Every finding is closed, and the change histories replay exactly.

**Companion.** Profile 0.47 (`1cf3f6cb…`) binds nothing new and stays a proposal.

**Consequence.** The implementation of Slice 1a-core's retrieval follows D4 0.41: both configurations, configuration 1 served by default, and the bench harness. Until the bench runs, the product's retrieval quality is D4 0.38's.

**Recommendation:** ratify D4 0.41 with evidence 1.43 at these hashes, bench plan 1.2 included, replacing D4 0.38 with evidence 1.40.

## 2. The bench's values

The bench needs your values before its freeze (D-122). Proposed:
- a margin `δ` of 2 percentage points of first-page recall;
- no language may lose more than 3 points;
- at least 60 independent episodes or sessions in each held-out set.

The latency limits are core §14.2's, unchanged: p95 at most 500 ms warm and 2 s cold.

**Recommendation:** accept these values. They can be changed before the freeze, never after.

## 3. The bench's data

- **(a) Real sessions.** May the bench use the UPMS development sessions as real-session data, locally on this machine, and run the candidate models on them (a stronger embedding model, a reranker)? Nothing would leave the host, and results are reported as counts and rates only. **Recommendation: yes.** Without real sessions the bench can only claim results on synthetic data.
- **(b) Chinese text.** Is there a source of real Chinese text you are willing to use? If not, Chinese is measured on planted-fact episodes only, and the report says so. **Recommendation:** name one if you have it; otherwise planted-fact only is acceptable.

## 4. Gate 0: the second machine (unchanged, D-152)

Probes P-2, P-3, P-8 and P-10 still wait for the second machine: its identity, its SSH endpoint, and whether it also holds the recovery-log copy.
