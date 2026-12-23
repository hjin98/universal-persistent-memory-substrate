# UPMS D4 Specification, Change Map (Candidate 0.80 → 0.81)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 0.81 answers the outside review of 0.80. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80.md` | `ef77af8e0870eb82099bcd229f86905303a524d6ffb1c8647946bc72430aa676` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81.md` | `11ed6a921f0565c0c149bd92725f8ac7447056b9aed4bcdbae69cc40291b346b` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-080-01 | R-46 rests on a separate D1 reading, put to the owner |
| F-080-02, F-080-03 | §10.5: tier, version, population, unknown, pages |
| F-080-04 | §10.5: the text line at every class; the release record |
| F-080-05 | R-46 promises no fit; §§10.3 and 22 state the measurement |
| F-080-06 | Evidence 1.83, Q4-7 |
| References | Front matter |

## Edits

### 0.81.1 title

Was:

````text
Slice 1a-core, Candidate 0.80

````

Now:

````text
Slice 1a-core, Candidate 0.81

````

### 0.81.2 revision 0.81

Was:

````text
by the owner's direction on SC-16C8C-01 (`UPMS_Owner_Direction_SC_16C8C_01_Waiting_Spans_2026-12-22.md`). It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.82. Change maps:
````

Now:

````text
by the owner's direction on SC-16C8C-01 (`UPMS_Owner_Direction_SC_16C8C_01_Waiting_Spans_2026-12-22.md`). **Revision 0.81** answers the outside review of 0.80 (`UPMS_D4_0_80_Evidence_1_82_Independent_Sol_Review.md`, NO-PASS, F-080-01 to -06): §10.5 defines the counts, their population, the unknown case and the text line; R-46 rests on a D1 reading of its own (`UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_2026-12-22.md`) and promises no page fit; §§10.3 and 22 state what a page was measured to hold. It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.83. Change maps:
````

### 0.81.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81_Change_History.md`;
````

### 0.81.4 author

Was:

````text
revision 0.80 by Claude (AI, Opus 5.6)
````

Now:

````text
revisions 0.80 and 0.81 by Claude (AI, Opus 5.6)
````

### 0.81.5 parents

Was:

````text
**For revisions 0.75 to 0.80:** D-207, core 6.34 and D2 1.18, ratified with 0.77 (D-208).
````

Now:

````text
**For revisions 0.75 to 0.81:** D-207, core 6.34 and D2 1.18, ratified with 0.77 (D-208). **For revisions 0.80 and 0.81:** the reading of D1 F-46.3 in `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_2026-12-22.md`; this revision is conditional on the owner's acceptance of it.
````

### 0.81.6 bound with

Was:

````text
Candidate_1_82.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_83.md` (the acceptance evidence)
````

### 0.81.7 §10.3 items per page

Was:

````text
about eight at recall, as the pinned tokenizer measured a one-item answer.
````

Now:

````text
about five at recall in the fixture measured for §22.
````

### 0.81.8 §10.5 waiting spans

Was:

````text
- **waiting spans**, in a `search` answer's `processing.unprocessed` (reading R-46). A span is counted under each reason that holds for it: **not yet indexed** (it is in the delta, §9.2), **not yet embedded** at the served embedding version (an embedding job waits for it), or **excluded from embedding** at that version (its input is over the model's limit, or no processor may receive it, §9.2; no job waits for it).
  - **Totals.** For each scope of the `effective_scope` and each reason, the answer states the exact number of eligible spans; for the first two reasons it also states the age of the oldest, in whole seconds from its commit to the evaluation. A scope and reason with no span may be left out, which states zero. A number the evaluation did not establish is stated as not evaluated, never as zero and never by leaving it out. Totals are never cut.
  - **Names.** For each reason the answer names, over all its scopes together, at most **10** spans (**initial default**) by record and span number: the most recently committed first, equal commits by record and then span number. It states how many it names of how many. The number is fixed: it depends on neither the page, the class, the allowance nor the room left, and a page that does not fit never shortens the list.
  - **Rendering.** Beside an absence statement the text rendering states the number of spans not yet embedded, the age of the oldest, the number excluded from embedding, and the spans named under both reasons. The release record holds the spans named, not those only counted;

````

Now:

````text
- **waiting spans**, in a `search` answer's `processing.unprocessed` (reading R-46). They are counted over the plan's population, the eligible spans that its filters admit at its snapshot, whichever window or page is served:
  - **indexing**: the spans in the delta of tier E1 at the plan's analyzer version (§9.3);
  - **embedding**: the spans, of original text or of a rendering, with some byte in a chunk of the served embedding version whose vector is not published, whatever the state of its job (none yet, queued, running, deferred or failed), except those of the next count;
  - **excluded**: the spans of a record that is recorded as excluded from embedding at that version, because its input is over the model's limit or no processor may receive it (§9.2).

  A span can count under indexing and under one of the other two.
  - **Numbers.** Each scope of the `effective_scope` has one entry with the three numbers, zero included, and, for indexing and embedding, the age of the oldest span counted: whole seconds from its commit to this evaluation's start by the database's clock, `null` where the number is zero. A number that this evaluation did not establish is `null` with status `unknown`, and so is its age; it is never stated as zero. An execution that stopped early leaves the numbers it established exact. Numbers are never cut.
  - **Names.** For each count the answer names at most **10** spans (**initial default**) by record and span number, over all scopes whose number is established: the latest commit position first, equal positions by record and then span number. It states how many it names and of how many; that total is a `lower_bound` while a scope's number is unknown. The limit of 10 is fixed: a page that does not fit never shortens the list.
  - **Pages.** Each page and window states its own evaluation, so a publication between two pages can lower a number. That alone does not keep a page from reproducing its window (§10.3).
  - **Text.** At every class, where a number is not zero or is unknown, the text rendering has one line with the three totals over all scopes, "at least" where a scope is unknown, and the age of the oldest span waiting for indexing and for embedding. Beside an absence statement that line also names the spans listed under embedding and under excluded.
  - **Release record.** It holds every span named in the JSON or in the text, but no span that is only counted. A span that an item cites is held for that item in any case;

````

### 0.81.9 §22 structure limit

Was:

````text
| Structure limit of a `search` answer | Orientation 2,500, recall 6,000, explanation and decision basis 12,000 reference tokens, each plus 600 per further scope. A one-item answer's structure over one scope measured about 1,950 with the pinned tokenizer, so orientation holds one item and recall about eight | §10.10 |
````

Now:

````text
| Structure limit of a `search` answer | Orientation 2,500, recall 6,000, explanation and decision basis 12,000 reference tokens, each plus 600 per further scope. A one-item answer's structure over one scope measured about 1,950 with the pinned tokenizer when D-186 was decided. A fixture measured on 22 December 2026, with no waiting span, took 2,560 to 2,700 for one item: there orientation held none and its search was re-issued at recall (§10.10), and recall held five items. The limits themselves are unchanged; whether orientation's should rise is an open D3 question | §10.10 |
````

### 0.81.10 §24 reading R-46

Was:

````text
| R-46 | A `search` answer states the exact number of waiting spans by scope and reason and the age of the oldest, and names at most 10 per reason, the newest first. This is how D1 F-46.3's "unprocessed spans … are listed" and D-205 A6's "the answer names it" are read: the loss is listed with its size, and its spans are not enumerated one by one. A span excluded from embedding is counted apart, so that it neither ages the backlog nor fills the list | SC-16C8C-01: §9.2 allows 10,000 waiting spans under a normal load, and each named span takes about 20 reference tokens in the JSON and as many again beside an absence, so a few hundred made every one-item page exceed the largest structure limit and `search` stopped answering. Ten names per reason, all lists full beside an absence, take about 1,000 of recall's 6,000. The exact routes still scan the delta or report it unevaluated (§9.2), so no exact result depends on the list | A reader who needs every waiting span's identity, which would be a read of its own with continuations |
````

Now:

````text
| R-46 | A `search` answer states the exact number of waiting spans by scope and kind and the age of the oldest, and names at most 10 of each kind, the newest first. It rests on the D1 reading that F-46.3's "listed" is met for unprocessed spans by their kind and exact number, stated in the answer, without each identity (`UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_2026-12-22.md`), and on the owner's narrowing of D-205 A6. An excluded span is counted apart, so that it neither ages the embedding backlog nor fills its list; it can still wait for indexing | SC-16C8C-01: §9.3 lets the delta reach 10,000 spans under a normal load. Each name takes about 20 reference tokens in the JSON and as many again in the text beside an absence, so a few hundred made every one-item page exceed the largest structure limit. Now 30 names in the JSON and 20 in the text, about 1,000 tokens, are the most that names can take. **Stated limits:** the backlog's size no longer decides whether a page fits, but no fit is promised: the rest of the structure has no bound of its own, and §10.10's refusal stays. The exact routes scan the delta or report it unevaluated (§9.3), so no exact result depends on the list | The owner's refusal of the D1 reading; a reader who needs every waiting span's identity, which would be a read of its own with continuations |
````
