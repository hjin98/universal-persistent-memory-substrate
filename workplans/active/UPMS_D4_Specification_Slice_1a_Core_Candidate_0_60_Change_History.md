# UPMS D4 Specification, Change Map (Candidate 0.59 → 0.60)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.60 repairs Astra's independent round three (`UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59.md` | `47975c8489309a8920ea4eb76db60127e94686669285d5ee79c5f9e9d91d82e8` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60.md` | `e87c56c02c6c3924f24b877a8f3166d68d776616a0aa705e38ab172542c3a1be` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-I11BR3-01 | Code only: §10.7 already judges the allowance against the page plus the margin first |
| F-I11BR3-02 | §10.7: stored filters judged again on continuation and re-issue; every offered call within the bound |
| F-I11BR3-03, -04 | Evidence 1.62 |

## Edits

### 0.60.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.59

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.60

````

### 0.60.2 kind: revision 0.60

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.61. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59_Change_History.md`;
````

Now:

````text
**Revision 0.60** repairs Astra's independent round three (`UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md`, NO-PASS): a recorded plan's filters are judged again when it is continued or re-issued, and every `discover` call offered on filters, the root's included, is offered only within the bound (§10.7, F-I11BR3-02). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.62. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60_Change_History.md`;
````

### 0.60.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62.md` (the acceptance evidence)
````

### 0.60.4 §10.7 stored and offered filters

Was:

````text
An operation that offers a `discover` call on filters it built, such as a narrowing's unexplored part on the root's filters merged with its own, offers it only when those filters are within the bound.
````

Now:

````text
A recorded plan's filters are judged again when the plan is continued or re-issued, and refused alike, so a plan recorded under no bound cannot carry larger ones. An operation that offers a `discover` call on filters, such as a narrowing's unexplored part on its root's filters and on those merged with its own, offers each only when its filters are within the bound (F-I11BR3-02).
````
