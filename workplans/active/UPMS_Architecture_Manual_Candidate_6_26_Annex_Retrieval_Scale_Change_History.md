# UPMS Architecture Manual, Retrieval-and-Scale Annex, Change History (6.21 → 6.26)

7 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.26 of the annex repairs F621-01 of the Codex review of 6.21 (`UPMS_Candidate_6_21_Independent_Review.md`), retained open by the ratification of core 6.25 and in the closure ledger (`UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md`). Each replaced passage is quoted verbatim; applied in order to the accepted annex of 6.21, the edits give 6.26 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F621-01 | T148 shares T167's resource-outcome qualification | R16.2 T148 |
| Editorial | Title and status | Header |

## Edits

### A.36R.1 title

Was:

````text
# UPMS Architecture Manual, Review Candidate 6.21: Retrieval-and-Scale Annex
````

Now:

````text
# UPMS Architecture Manual, Review Candidate 6.26: Retrieval-and-Scale Annex
````

### A.36R.2 status

Was:

````text
**Status: proposed D3 architecture, part of review candidate 6.21; not accepted-current and not implementation-qualified.** This annex is read with the core of candidate 6.21 (`UPMS_Architecture_Manual_Review_Candidate_6_21.md`), which names it in its §1,
````

Now:

````text
**Status: proposed D3 architecture, part of review candidate 6.26; not accepted-current and not implementation-qualified.** Revision 6.26 changes only T148 (F621-01 of `UPMS_Candidate_6_21_Independent_Review.md`; change history A.36), and the annex of 6.21 stays accepted-current until it is ratified. This annex is read with the core of candidate 6.26 (`UPMS_Architecture_Manual_Review_Candidate_6_26.md`), which names it in its §1, and its text below otherwise reads as revision 6.21 left it: where it says "the core of candidate 6.21" it means that core,
````

### A.36R.3 T148 (F621-01)

Was:

````text
| T148 | Hidden sources (RT5): a reader without `read` on a tagged record that matches gets the same coverage text and counts as a reader for whom no hidden match exists; `scope_note` is present in both |
````

Now:

````text
| T148 | Hidden sources (RT5): under the **same resource outcome** (T167: both worlds admitted and complete, or both stopped at the same point), a reader without `read` on a tagged record that matches gets the same coverage text and counts as a reader for whom no hidden match exists; `scope_note` is present in both. Where hidden work changes the resource outcome, T167's resource-outcome boundary governs: each world reports its own execution status, and neither shows anything computed from hidden content |
````
