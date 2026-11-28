# UPMS Retrieval Method, Change History (D2 Candidate 1.12 → 1.13)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.13 repairs the Claude review `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` (not independent), which recommended NO-PASS for 1.12. Each replaced passage is quoted verbatim; applied in order to 1.12, the edits give 1.13 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_12.md` | `43d9d6ef548e6e67978b65190576cb0c8999dafcad126f5e6087c8e1bff625f6` |
| `UPMS_Retrieval_Method_D2_Candidate_1_13.md` | `bb6487c66c80180f3627b9a17d864dab3cff854571aced0b39604c0af2be766a` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-P52-01 | `E` and `G` rest on core candidate 6.30 §10.4.2 item 2 instead of core 6.25's two-part rule; the task charge of `G` is marked as the author's proposal, not D-186 |
| P52-7 | `G` enters admission (measured, not estimated), the runtime cut and `k*`'s named components; `E`'s counts are summary counts |
| P52-8 | D-188 is recorded in §7.4 and beside `t(π)` |
| P52-13 | The acceptance route names D1 1.22, core 6.29 and core candidate 6.30; `G` is told apart from `g_f` and `g` |

## Edits

### 1.13.1 title

Was:

````text
# UPMS Retrieval Method: D2 Candidate 1.12

````

Now:

````text
# UPMS Retrieval Method: D2 Candidate 1.13

````

### 1.13.2 kind

Was:

````text
first candidate, revision 1.12.
````

Now:

````text
first candidate, revision 1.13.
````

### 1.13.3 kind: revision 1.13

Was:

````text
 (`UPMS_Retrieval_Method_D2_Candidate_1_12_Change_History.md`).
````

Now:

````text
 (`UPMS_Retrieval_Method_D2_Candidate_1_12_Change_History.md`); revision 1.13 repairs the Claude review `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` (not independent): `E` and `G` rest on core candidate 6.30, the task charge of `G` is marked as a proposal, `G` enters admission, the runtime cut and `k*`, and the engine cap covers the query embedding per build (D-188) (`UPMS_Retrieval_Method_D2_Candidate_1_13_Change_History.md`).
````

### 1.13.4 author

Was:

````text
recorded as D-186. No subagents were used.
````

Now:

````text
recorded as D-186; revision 1.13 under the owner's delegation of regular decisions (D-147). No subagents were used.
````

### 1.13.5 acceptance route

Was:

````text
reviewed against the accepted-current D1 1.20 and core 6.21 with its retrieval-and-scale annex, then ratification by the product owner.
````

Now:

````text
reviewed against the accepted-current D1 1.22 and core 6.29 with retrieval annex 6.28, together with core candidate 6.30, which this revision needs; then ratification by the product owner.
````

### 1.13.6 t(π)

Was:

````text
| `t̂(π)`, `t(π)` | Predicted and measured elapsed engine time of a plan (§12's engine component) | seconds |
````

Now:

````text
| `t̂(π)`, `t(π)` | Predicted and measured elapsed engine time of a plan (§12's engine component). The engine cap of §7.4 bounds more: each build of a response, the query embedding included (D-188), so §12's similarity-search and inference components fall under the cap though `t` does not count them | seconds |
````

### 1.13.7 G row

Was:

````text
for a result that counts the two apart (D-186). It carries no memory text, and is bounded per response by a per-class structure limit.
````

Now:

````text
for a result that counts the two apart (D-186; core candidate 6.30 §10.4.2 item 2). It carries no memory text, and is bounded per response by a per-class structure limit that grows with the number of scopes the response covers (core 6.30 §14.2). (`G` is unrelated to the predictor `g_f` of §7.1 and to the route group `g` of §6.)
````

### 1.13.8 E row

Was:

````text
(status, error codes, sizes and bounds, counts, next-call hints), which carries no memory text (core 6.25 §10.4.2 item 2);
````

Now:

````text
(status, error codes, sizes and bounds, summary counts, the cut statement, next-call hints and, for a read of records, the scope statement), which carries no memory text (core candidate 6.30 §10.4.2 item 2);
````

### 1.13.9 §7.3 G

Was:

````text
 `G` is bounded per response by the class's structure limit, which D4 sets as an initial default, and enters `X`. The task budget's returned-context component bounds `C + G` over a task (D-186).
````

Now:

````text
 `G` is bounded per response by the class's structure limit (core 6.30 §14.2; initial defaults there), and enters `X`. The task budget's returned-context component bounds `C + G` over a task. That charge is the author's proposal with D-186's realization (core 6.30 §10.4.2 item 2), not part of D-186, and binds only through ratification. **`G` in the other rules.** Admission (§7.2) estimates `C`, not `G`: `G` is measured when the response is assembled. A page whose structure exceeds its limit is cut like one whose content does (§7.4). A part that fits `C` but not `G` is a named budget component for `k*` (§10.1).
````

### 1.13.10 §7.4 cap and cut

Was:

````text
Every search runs under hard caps on measured elapsed engine time and on internal tokens, at its effective budget;
````

Now:

````text
Every search runs under hard caps on measured elapsed engine time and on internal tokens, at its effective budget. The engine cap bounds each build of a response, the query embedding included (D-188), so a response assembled again after a failed release check spends one cap per build;
````

### 1.13.11 §7.4 G cut

Was:

````text
Returned context beyond its limit is cut by the ordering of §6 and the cut is reported.
````

Now:

````text
Returned context beyond its limit, `C` or `G`, is cut by the ordering of §6 and the cut is reported.
````

### 1.13.12 §10.1 named component

Was:

````text
or settling them as well would exceed a named budget component.
````

Now:

````text
or settling them as well would exceed a named budget component (`G`'s structure limit included, §7.3).
````
