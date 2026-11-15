# UPMS Retrieval-and-Scale Annex, Change History A.38R (Annex 6.26 → 6.28)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.28 of the annex repairs SC627-03 of `UPMS_Core_6_27_Astra_Review.md`. Core 6.27's unproven restore could not meet R12's unconditional proof requirement.
- **R11** lists core 6.28's new deletion state, `managed_complete` (SC627-02).
- **R12 item 1** admits minimum service after an unproven restore, but only after the owner's acknowledgment and under core §12.7's containment.
- **T156** is scoped accordingly.

There is no annex 6.27: core 6.27 was reviewed with annex 6.26. Every other rule of annex 6.26 is kept. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |

## Edits

### A.38R.1 title

Was:

````text
# UPMS Architecture Manual, Review Candidate 6.26: Retrieval-and-Scale Annex
````

Now:

````text
# UPMS Architecture Manual, Review Candidate 6.28: Retrieval-and-Scale Annex
````

### A.38R.2 status

Was:

````text
**Status: proposed D3 architecture, part of review candidate 6.26; not accepted-current and not implementation-qualified.** Revision 6.26 changes only T148 (F621-01 of `UPMS_Candidate_6_21_Independent_Review.md`; change history A.36), and the annex of 6.21 stays accepted-current until it is ratified. This annex is read with the core of candidate 6.26 (`UPMS_Architecture_Manual_Review_Candidate_6_26.md`), which names it in its §1,
````

Now:

````text
**Status: proposed D3 architecture, part of review candidate 6.28; not accepted-current and not implementation-qualified.** Revision 6.28 changes only R11's list of states, R12 item 1 and T156, for optional backup (owner decisions D-163 and D-164; SC627-02 and SC627-03 of `UPMS_Core_6_27_Astra_Review.md`; change history A.38R). Revision 6.26 changed only T148 (F621-01 of `UPMS_Candidate_6_21_Independent_Review.md`; change history A.36). The annex of 6.26 stays accepted-current until this revision is ratified. This annex is read with the core of candidate 6.28 (`UPMS_Architecture_Manual_Review_Candidate_6_28.md`), which names it in its §1,
````

### A.38R.3 R11 states

Was:

````text
The states of §12.4 are kept (`requested`, `serving_blocked`, `purging`, `purge_failed`, `purged_live`, `complete`).
````

Now:

````text
The states of §12.4 are kept (`requested`, `serving_blocked`, `purging`, `purge_failed`, `purged_live`, `managed_complete`, `complete`).
````

### A.38R.4 R12 item 1

Was:

````text
1. **Minimum service** after a restore: the fidelity plane with the latest recovery-log position proven (§12.4), then E0.
````

Now:

````text
1. **Minimum service** after a restore: the fidelity plane with the latest recovery-log position proven (§12.4), then E0. A restore from an archive that cannot prove the latest position reaches minimum service only after the owner's acknowledgment of the unproven interval, and under the containment of §12.7 until the restore review.
````

### A.38R.5 T156

Was:

````text
| T156 | Minimum recovery service (R12): after a restore, E0 serves before E1 is rebuilt; lexical plans report E1 unavailable and state no absence |
````

Now:

````text
| T156 | Minimum recovery service (R12): after a restore, E0 serves before E1 is rebuilt; lexical plans report E1 unavailable and state no absence. After an unproven restore, nothing serves before the owner's acknowledgment, and then only within §12.7's containment (core T176) |
````
