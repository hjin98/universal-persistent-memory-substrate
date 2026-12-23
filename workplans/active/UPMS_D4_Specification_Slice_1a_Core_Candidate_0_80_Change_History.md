# UPMS D4 Specification, Change Map (Candidate 0.79 → 0.80)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 0.80 carries out the owner's direction on SC-16C8C-01. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79.md` | `ab13f7e63ffcba109a285e4f145b245d42468754a8e8ba18effb17e885459ebc` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80.md` | `ef77af8e0870eb82099bcd229f86905303a524d6ffb1c8647946bc72430aa676` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-16C8C-01 | §§10.4, 10.5, 10.10 and reading R-46 |
| References | Front matter |

## Edits

### 0.80.1 title

Was:

````text
Slice 1a-core, Candidate 0.79

````

Now:

````text
Slice 1a-core, Candidate 0.80

````

### 0.80.2 revision 0.80

Was:

````text
It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.81. Change maps:
````

Now:

````text
**Revision 0.80** bounds the list of waiting spans that a `search` answer names, and always states their exact number (§§10.4, 10.5, 10.10, reading R-46), by the owner's direction on SC-16C8C-01 (`UPMS_Owner_Direction_SC_16C8C_01_Waiting_Spans_2026-12-22.md`). It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.82. Change maps:
````

### 0.80.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80_Change_History.md`;
````

### 0.80.4 date

Was:

````text
**Date:** 4 December 2026

````

Now:

````text
**Date:** 22 December 2026

````

### 0.80.5 author

Was:

````text
revision 0.70 after the owner's answer "Adopt as recommended" (3 December 2026), recorded as D-205.
````

Now:

````text
revision 0.70 after the owner's answer "Adopt as recommended" (3 December 2026), recorded as D-205; revision 0.80 by Claude (AI, Opus 5.6) after the owner's answer "Short list plus totals" (22 December 2026).
````

### 0.80.6 parents

Was:

````text
**For revisions 0.75 to 0.79:**
````

Now:

````text
**For revisions 0.75 to 0.80:**
````

### 0.80.7 bound with

Was:

````text
Candidate_1_81.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_82.md` (the acceptance evidence)
````

### 0.80.8 §10.4 absence

Was:

````text
Spans not yet embedded do not make the similarity tier unavailable; the answer names them in `processing.unprocessed` beside the statement (D-205 A6).
````

Now:

````text
Spans not yet embedded do not make the similarity tier unavailable; the answer reports them in `processing.unprocessed` beside the statement, as §10.5 states (D-205 A6, reading R-46).
````

### 0.80.9 §10.5 unprocessed

Was:

````text
`processing.unprocessed` names spans not yet indexed or embedded, and languages served by n-grams only.
````

Now:

````text
`processing.unprocessed` reports the spans not yet indexed or embedded, as the next bullet states for `search`, and names the languages served by n-grams only.
````

### 0.80.10 §10.5 waiting spans

Was:

````text
since this slice has no objections (D-205 A9, §21);

````

Now:

````text
since this slice has no objections (D-205 A9, §21);
- **waiting spans**, in a `search` answer's `processing.unprocessed` (reading R-46). A span is counted under each reason that holds for it: **not yet indexed** (it is in the delta, §9.2), **not yet embedded** at the served embedding version (an embedding job waits for it), or **excluded from embedding** at that version (its input is over the model's limit, or no processor may receive it, §9.2; no job waits for it).
  - **Totals.** For each scope of the `effective_scope` and each reason, the answer states the exact number of eligible spans; for the first two reasons it also states the age of the oldest, in whole seconds from its commit to the evaluation. A scope and reason with no span may be left out, which states zero. A number the evaluation did not establish is stated as not evaluated, never as zero and never by leaving it out. Totals are never cut.
  - **Names.** For each reason the answer names, over all its scopes together, at most **10** spans (**initial default**) by record and span number: the most recently committed first, equal commits by record and then span number. It states how many it names of how many. The number is fixed: it depends on neither the page, the class, the allowance nor the room left, and a page that does not fit never shortens the list.
  - **Rendering.** Beside an absence statement the text rendering states the number of spans not yet embedded, the age of the oldest, the number excluded from embedding, and the spans named under both reasons. The release record holds the spans named, not those only counted;

````

### 0.80.11 §10.10 coverage bound

Was:

````text
Coverage is part of the page and has no bound of its own: coverage that makes the smallest page exceed the class's limits is `page_over_limits`.
````

Now:

````text
Coverage is part of the page and has no bound of its own, except that a `search` answer names a fixed number of waiting spans at most (§10.5): coverage that makes the smallest page exceed the class's limits is `page_over_limits`.
````

### 0.80.12 §24 reading R-46

Was:

````text
| R-45 | A purged unit
````

Now:

````text
| R-46 | A `search` answer states the exact number of waiting spans by scope and reason and the age of the oldest, and names at most 10 per reason, the newest first. This is how D1 F-46.3's "unprocessed spans … are listed" and D-205 A6's "the answer names it" are read: the loss is listed with its size, and its spans are not enumerated one by one. A span excluded from embedding is counted apart, so that it neither ages the backlog nor fills the list | SC-16C8C-01: §9.2 allows 10,000 waiting spans under a normal load, and each named span takes about 20 reference tokens in the JSON and as many again beside an absence, so a few hundred made every one-item page exceed the largest structure limit and `search` stopped answering. Ten names per reason, all lists full beside an absence, take about 1,000 of recall's 6,000. The exact routes still scan the delta or report it unevaluated (§9.2), so no exact result depends on the list | A reader who needs every waiting span's identity, which would be a read of its own with continuations |
| R-45 | A purged unit
````
