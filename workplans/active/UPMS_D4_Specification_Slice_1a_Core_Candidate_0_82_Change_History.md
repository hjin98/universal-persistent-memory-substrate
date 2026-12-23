# UPMS D4 Specification, Change Map (Candidate 0.81 → 0.82)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 0.82 answers the outside review of 0.81. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81.md` | `11ed6a921f0565c0c149bd92725f8ac7447056b9aed4bcdbae69cc40291b346b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82.md` | `5e1a77c2049806f0e205f5001c1a605958f191e121d510344c3ba415004117a9` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-081-01 | The D1 reading, revision r2 |
| F-081-02 | §10.5, Text: the age and names of a partial set |
| F-081-03 | §10.5, Release |
| F-081-04 | The separate count for excluded spans is dropped (§10.5, R-46) |
| F-081-05 to -07 | Evidence 1.84, Q4-7 |
| References | Front matter |

## Edits

### 0.82.1 title

Was:

````text
Slice 1a-core, Candidate 0.81

````

Now:

````text
Slice 1a-core, Candidate 0.82

````

### 0.82.2 revision 0.82

Was:

````text
It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.83. Change maps:
````

Now:

````text
**Revision 0.82** answers the outside review of 0.81 (`UPMS_D4_0_81_Evidence_1_83_Independent_2_Sol_Review.md`, F-081-01 to -03): §10.5 states an age only over the spans counted, says that the release check covers the counts, and no longer counts excluded spans apart. It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.84. Change maps:
````

### 0.82.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82_Change_History.md`;
````

### 0.82.4 author

Was:

````text
revisions 0.80 and 0.81 by Claude (AI, Opus 5.6)
````

Now:

````text
revisions 0.80 to 0.82 by Claude (AI, Opus 5.6)
````

### 0.82.5 parents

Was:

````text
**For revisions 0.75 to 0.81:**
````

Now:

````text
**For revisions 0.75 to 0.82:**
````

### 0.82.6 parents, D1 reading

Was:

````text
**For revisions 0.80 and 0.81:** the reading of D1 F-46.3 in `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_2026-12-22.md`;
````

Now:

````text
**For revisions 0.80 to 0.82:** the reading of D1 F-46.3 in `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md`;
````

### 0.82.7 bound with

Was:

````text
Candidate_1_83.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_84.md` (the acceptance evidence)
````

### 0.82.8 §10.5 waiting spans

Was:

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

Now:

````text
- **waiting spans**, in a `search` answer's `processing.unprocessed` (reading R-46). They are counted over the plan's population, the eligible spans that its filters admit at its snapshot, whichever window or page is served:
  - **indexing**: the spans in the delta of tier E1 at the plan's analyzer version (§9.3);
  - **embedding**: the spans, of original text or of a rendering, with some byte in a chunk of the served embedding version whose vector is not published, whatever the state or outcome of its job.

  A span can count under both.
  - **Numbers.** Each scope of the `effective_scope` has one entry with both numbers, zero included, and with each the age of the oldest span counted: whole seconds from its commit to this evaluation's start by the database's clock, `null` where the number is zero. A number that this evaluation did not establish is `null` with status `unknown`, and so is its age; it is never stated as zero. An execution that stopped early leaves the numbers it established exact. Numbers are never cut.
  - **Names.** For each count the answer names at most **10** spans (**initial default**) by record and span number, over all scopes whose number is established: the latest commit position first, equal positions by record and then span number. It states how many it names and of how many; that total is a `lower_bound` while a scope's number is unknown. The limit of 10 is fixed: a page that does not fit never shortens the list.
  - **Pages.** Each page and window states its own evaluation, so a publication between two pages can lower a number. That alone does not keep a page from reproducing its window (§10.3).
  - **Text.** At every class, where a number is not zero or is unknown, the text rendering has one line with both totals over all scopes and the age of the oldest span **counted** under each. Where some scope's number is unknown the total reads "at least", and the line says that the age and the names leave that scope out; where every scope's is unknown it reads "unknown", with no age. Beside an absence statement the line also names the spans listed under embedding, with "n of m" when the list is cut.
  - **Release.** The release record holds every span named in the JSON or in the text, but no span that is only counted; an answer that names a span has a release record even when it has no item. The counts are released with the answer: where the caller's `read` in a scope counted, or that scope's barrier epoch, changed after the evaluation, the answer is assembled again before its release, although no span that is only counted is a released item (§§13.1, 13.2, core §8.2);

````

### 0.82.9 §24 reading R-46

Was:

````text
| R-46 | A `search` answer states the exact number of waiting spans by scope and kind and the age of the oldest, and names at most 10 of each kind, the newest first. It rests on the D1 reading that F-46.3's "listed" is met for unprocessed spans by their kind and exact number, stated in the answer, without each identity (`UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_2026-12-22.md`), and on the owner's narrowing of D-205 A6. An excluded span is counted apart, so that it neither ages the embedding backlog nor fills its list; it can still wait for indexing | SC-16C8C-01: §9.3 lets the delta reach 10,000 spans under a normal load. Each name takes about 20 reference tokens in the JSON and as many again in the text beside an absence, so a few hundred made every one-item page exceed the largest structure limit. Now 30 names in the JSON and 20 in the text, about 1,000 tokens, are the most that names can take. **Stated limits:** the backlog's size no longer decides whether a page fits, but no fit is promised: the rest of the structure has no bound of its own, and §10.10's refusal stays. The exact routes scan the delta or report it unevaluated (§9.3), so no exact result depends on the list | The owner's refusal of the D1 reading; a reader who needs every waiting span's identity, which would be a read of its own with continuations |
````

Now:

````text
| R-46 | A `search` answer states the exact number of waiting spans by scope and kind and the age of the oldest, and names at most 10 of each kind, the newest first. It rests on the D1 reading that F-46.3's "listed" is met for unprocessed spans by their kind and exact number, stated in the answer, without each identity (`UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md`), and on the owner's narrowing of D-205 A6. A span recorded as excluded from embedding has no vector, so it counts under embedding | SC-16C8C-01: §9.3 lets the delta reach 10,000 spans under a normal load. Each name takes about 20 reference tokens in the JSON and as many again in the text beside an absence, so a few hundred made every one-item page exceed the largest structure limit. Now 20 names in the JSON and 10 in the text, about 600 tokens, are the most that names can take. **Stated limits:** the backlog's size no longer decides whether a page fits, but no fit is promised: the rest of the structure has no bound of its own, and §10.10's refusal stays. The author found no way in this slice for a span that a reader may read to be excluded for good: the chunker windows every long input (§9.7), and a record that no processor may receive carries a restriction tag, which this slice gives no semantics, so that every reader is denied (§§7.1, 9.2). A later slice that changes either would make the embedding age grow without end, and would need the count apart. The exact routes scan the delta or report it unevaluated (§9.3), so no exact result depends on the list | The owner's refusal of the D1 reading; a reader who needs every waiting span's identity, which would be a read of its own with continuations |
````
