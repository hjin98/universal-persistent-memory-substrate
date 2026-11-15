# UPMS Evidence Specification, Change Map (Candidate 1.49 → 1.50)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.50 repairs F-D447-01 of `UPMS_D4_0_47_Backup_Repairs_Astra_Review.md`, an obligation inherited from D4 0.41's restore rule that D4 0.43 to 0.47 forbid:
- **C-14.4-8:** now states the current rule. Without a decision or an outcome row, the scope is contained whether or not preconditions hold, and the entry is listed and kept across restarts. It maps to BK-10 (c) and (h).
- **T13 (g):** its oracle is split. On the earlier cut, the second narrowing has no surviving outcome evidence, so it stays unresolved and contained. On the promoted replica, its committed outcome row survives, so its commit is recovered and the narrowing applied.
- **Unchanged:** C-14.4-6's recorded-outcome branch and RL-1 (n)'s intact-store control.

It also names D4 0.48, which changes no rule. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_49.md` | `35986be1532b0f0d934ad8cea7aed1f233a6407dfe01c0b9bf1966042b87f0d9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |

## Edits

### 1.50.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.49
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.50
````

### 1.50.2 kind

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_49_Change_History.md`.
````

Now:

````text
**Revision 1.50** replaces the inherited C-14.4-8 obligation and splits T13 (g)'s oracle (F-D447-01). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50_Change_History.md`.
````

### 1.50.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_47.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_53.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_54.md` ("profile §n");
````

### 1.50.4 T13 (g)

Was:

````text
restore a cut preceding both, and separately promote the data replica that holds the second's idempotency row: both narrowings are in force afterwards in both restores, and an entry whose outcome cannot be established leaves its scope contained `restore_unresolved`, never voided
````

Now:

````text
restore a cut preceding both, and separately promote the data replica that holds the second's idempotency row. **Earlier cut:** the first narrowing is in force from its decision; the second has neither a decision nor an outcome row, so it is listed in `unresolved_entries`, its scope is contained `restore_unresolved`, and it is neither committed nor voided, even though its preconditions hold after the first is replayed (D4 §14.4 step 3). **Promoted replica:** the second's committed outcome row survives, so its `commit` is recovered and both narrowings are in force
````

### 1.50.5 appendix B intro

Was:

````text
The normative clauses of the **D4 specification 0.47**,
````

Now:

````text
The normative clauses of the **D4 specification 0.48**,
````

### 1.50.6 C-14.4-8

Was:

````text
| C-14.4-8 | Undecided, no row, preconditions hold: commit applied and decision appended | T13(g) | covered |  |
````

Now:

````text
| C-14.4-8 | Undecided, no row: the scope is contained whether or not preconditions hold; the entry is listed in `unresolved_entries` and never decided at start-up | BK-10 (c), (h), T13 (g) earlier cut | covered | revised in 1.50 (F-D447-01): D4 0.41's "preconditions hold: commit applied and decision appended" is forbidden since D4 0.43 (SC-D442-01) |
````

### 1.50.7 appendix A: 1.50

Was:

````text
- **Read directly for revision 1.49:**
````

Now:

````text
- **Read directly for revision 1.50:** the Astra review of the D4 0.47 package; evidence §4.5 T13 and Appendix B C-14.4.
- **Read directly for revision 1.49:**
````
