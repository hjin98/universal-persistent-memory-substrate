# UPMS Evidence Specification, Change Map (Candidate 1.82 → 1.83)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 1.83 is bound with D4 0.81. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_82.md` | `fd79c38eac688e9c7f1964e808ff29b496a6a7fc51aab44ac41adce48766d165` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_83.md` | `ca742e3224e40d38924a805c5ca52e823b42a533b5f5f4ba056a2a0c72c46894` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-080-03, F-080-04, F-080-05, F-080-06 | Q4-7, C-10.5-10 and C-10.5-15 |
| References | Front matter |

## Edits

### 1.83.1 title

Was:

````text
Slice 1a-core, Candidate 1.82

````

Now:

````text
Slice 1a-core, Candidate 1.83

````

### 1.83.2 revision 1.83

Was:

````text
and C-10.4-4, C-10.5-10 and Q4-4 are restated. Appendix B's counts are unchanged.

````

Now:

````text
and C-10.4-4, C-10.5-10 and Q4-4 are restated. Appendix B's counts are unchanged.

**Revision 1.83** is bound with D4 0.81 and answers the outside review of 1.82 (`UPMS_D4_0_80_Evidence_1_82_Independent_Sol_Review.md`, F-080-03 to -06): Q4-7 is restated with pinned fixtures, and C-10.5-10 and C-10.5-15 follow D4 §10.5. Appendix B's counts are unchanged.

````

### 1.83.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_82_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_83_Change_History.md`; for 1.55
````

### 1.83.4 bound with

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80.md` ("D4 §n")
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81.md` ("D4 §n")
````

### 1.83.5 Q4-7

Was:

````text
| Q4-7 WAITING-1 | D4 §9.2, §10.4, §10.5, §10.10, §24 R-46 (SC-16C8C-01) | In one scope and then in two, with commit times set by the harness: 0, 1, 10, 11 and 300 readable spans not yet indexed and not yet embedded, one older span excluded from embedding for its length, and beside them waiting spans the reader may not read. Once, 10,000 waiting spans. At each, `search` at recall and at decision basis, `page_size` 1 and default, with a match and with none, the task allowance ample; and with one scope's waiting spans not established | Every answer is served: none states `recovery_unavailable{page_over_limits}`. Each total equals the reference count by scope and reason, and each age the reference commit's. The names are the newest 10, or all when there are fewer, with "n of m" stated; the excluded span is counted apart and sets no age. The list is the same at both classes and both page sizes. The unreadable spans change no number, age or name. The unestablished total is stated as not evaluated. Beside the absence the text states the numbers, the age and the names. The release record holds the named spans and none only counted | Name every span; drop the total of a cut list; count only the named spans; oldest first; count the excluded span as waiting; state an unestablished total as zero; shorten the list to fit the page; count unreadable spans |
````

Now:

````text
| Q4-7 WAITING-1 | D4 §9.2, §9.3, §10.3, §10.4, §10.5, §10.10, §13.1, §24 R-46 (SC-16C8C-01) | The harness sets commit times, publishes per tier and compares with a reference count over E0. Task allowance ample; recall and decision basis; `page_size` 1 and default. **(a) Sizes.** One scope with 0, 1, 10, 11 and 300 readable spans that wait for indexing and embedding, some in one commit; once 10,000. **(b) Different sets.** Two scopes, each with 12 spans that wait for indexing only and 12 others that wait for embedding only, and 12 older spans recorded as excluded, seeded through the indexer's own record of an input over the limit; E1 and A otherwise published. Search with a match, and with none so that absence is stated. **(c) Hidden and filtered.** (b) with newer and older waiting spans the reader may not read, and separately with older readable ones outside the plan's time filter. **(d) Unknown.** (b) with the count of one scope stopped by a failpoint before it is established, and once by the work budget after it is. **(e) Continuing.** (b) paged within a window and into a later window, one tier publishing between two calls. **(f) Tight page.** A plan whose one-item structure is measured first, with the structure limit then set by the harness to one token less than that page and the margin need | (a) Every fixture is delivered at the class asked, and the structure at 10,000 exceeds that at 11 only by digits and by any part stated as unevaluated. The numbers and ages equal the reference; at 0 the ages are null. The names are the newest 10, or all when fewer, ties by record and span number, with "n of m". (b) The three lists differ and equal the reference sets' newest 10 over both scopes; excluded spans set no embedding age. The text line states the three totals and two ages with the match too, and beside the absence it names both embedding lists: 50 names in both texts together. The release record holds exactly the spans named or cited. (c) Neither changes any number, age or name. (d) Before: that scope's numbers are null and `unknown`, the totals lower bounds of the other scope's, the text "at least". After: exact. (e) Each page states its own evaluation, and the publication refuses no page. (f) The list keeps its 10 names, and the answer is §10.10's recovery | Name every span; drop the total of a cut list; count only the named; oldest first; one list for two counts; count an excluded span as waiting; an unknown number as zero; the unknown scope left out without a lower bound; filtered or unreadable spans counted; the line only beside an absence; shorten the list to fit; named spans missing from the release record |
````

### 1.83.6 C-10.5-10

Was:

````text
| C-10.5-10 | `processing.unprocessed` states the exact number of waiting spans by scope and reason and the age of the oldest, names at most 10 per reason, the newest first, with "n of m", and names n-gram-only languages | O4, T60, Q4-7 | covered | 1.82: restated for D4 0.80 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````

Now:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding and of those excluded, each exact or `unknown`, and the age of the oldest waiting; it names at most 10 of each kind, the newest first, with "n of m"; it names n-gram-only languages | O4, T60, Q4-7 | covered | 1.82, 1.83: restated for D4 0.81 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````

### 1.83.7 C-10.5-15

Was:

````text
| C-10.5-15 | Text carries class limitations (status, skipped parts, capture gaps, scope note) for `recall`+ | T160, T164, V-33 | covered | V-33 (1.3) exercises: "Skipped parts" text never stimulated; classes above `recall` not each run; earlier note:  |
````

Now:

````text
| C-10.5-15 | Text carries class limitations (status, skipped parts, capture gaps, scope note) for `recall`+, and the line of waiting spans at every class | T160, T164, V-33, Q4-7 | covered | V-33 (1.3) exercises: "Skipped parts" text never stimulated; classes above `recall` not each run; earlier note:  |
````
