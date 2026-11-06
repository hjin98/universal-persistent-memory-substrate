# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.8 → 0.9)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.9 adds one clarification (Q16): when each value of `execution.total.status` is produced. Each replaced passage is quoted verbatim; applied in order to 0.8, the edits give 0.9 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8.md` | `9dc56c71da07d982c0cf1a2b83b4cc146ab694c187d9af98af4f8d0df5b87d15` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| Q16 §10.5 total status values without production rules | `exact`, `lower_bound` and `unknown` each have a condition; `estimate` is not produced in this slice | §10.5 |

## Edits

### D4.9.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.8
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.9
````

### D4.9.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 conditional on D-123. Revision 0.8 resolves fifteen ambiguities found by the author's clause-level reconciliation against the evidence specification (Q1 to Q15 in `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8_Change_History.md`). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 states when each total status is produced (Q16), found while writing its evidence. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9_Change_History.md`.
````

### D4.9.3 Bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_0.md`
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2.md`
````

### D4.9.4 Q16 total status

Was:

````text
`execution.total.status` is `exact`, `lower_bound`, `estimate` or `unknown`; a page limit on a complete execution reports `exact` with `returned` (T165).
````

Now:

````text
`execution.total.status` is `exact`, `lower_bound`, `estimate` or `unknown`: `exact` when every segment and the delta were evaluated, whatever the page limit (a page limit on a complete execution reports `exact` with `returned`, T165); `lower_bound` when a cap stopped counting; `unknown` when some part was left unevaluated and its count cannot be bounded from eligible statistics; `estimate` is not produced in this slice, since no total is computed from statistics alone (D2 §6 item 3).
````
