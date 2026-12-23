# UPMS Evidence Specification, Change Map (Candidate 1.83 → 1.84)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 1.84 is bound with D4 0.82. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_83.md` | `ca742e3224e40d38924a805c5ca52e823b42a533b5f5f4ba056a2a0c72c46894` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_84.md` | `b7d058028c9466a467d1150f265d0c1131de301b2c88489d95b9e370d953b80d` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-081-02 to F-081-07 | Q4-7 and C-10.5-10 |
| References | Front matter |

## Edits

### 1.84.1 title

Was:

````text
Slice 1a-core, Candidate 1.83

````

Now:

````text
Slice 1a-core, Candidate 1.84

````

### 1.84.2 revision 1.84

Was:

````text
Q4-7 is restated with pinned fixtures, and C-10.5-10 and C-10.5-15 follow D4 §10.5. Appendix B's counts are unchanged.

````

Now:

````text
Q4-7 is restated with pinned fixtures, and C-10.5-10 and C-10.5-15 follow D4 §10.5. Appendix B's counts are unchanged.

**Revision 1.84** is bound with D4 0.82 and answers the outside review of 1.83 (`UPMS_D4_0_81_Evidence_1_83_Independent_2_Sol_Review.md`, F-081-02 to -07): Q4-7's cases force the state each one checks, and excluded spans are no longer counted apart. Appendix B's counts are unchanged.

````

### 1.84.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_83_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_84_Change_History.md`; for 1.55
````

### 1.84.4 bound with

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81.md` ("D4 §n")
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82.md` ("D4 §n")
````

### 1.84.5 Q4-7

Was:

````text
| Q4-7 WAITING-1 | D4 §9.2, §9.3, §10.3, §10.4, §10.5, §10.10, §13.1, §24 R-46 (SC-16C8C-01) | The harness sets commit times, publishes per tier and compares with a reference count over E0. Task allowance ample; recall and decision basis; `page_size` 1 and default. **(a) Sizes.** One scope with 0, 1, 10, 11 and 300 readable spans that wait for indexing and embedding, some in one commit; once 10,000. **(b) Different sets.** Two scopes, each with 12 spans that wait for indexing only and 12 others that wait for embedding only, and 12 older spans recorded as excluded, seeded through the indexer's own record of an input over the limit; E1 and A otherwise published. Search with a match, and with none so that absence is stated. **(c) Hidden and filtered.** (b) with newer and older waiting spans the reader may not read, and separately with older readable ones outside the plan's time filter. **(d) Unknown.** (b) with the count of one scope stopped by a failpoint before it is established, and once by the work budget after it is. **(e) Continuing.** (b) paged within a window and into a later window, one tier publishing between two calls. **(f) Tight page.** A plan whose one-item structure is measured first, with the structure limit then set by the harness to one token less than that page and the margin need | (a) Every fixture is delivered at the class asked, and the structure at 10,000 exceeds that at 11 only by digits and by any part stated as unevaluated. The numbers and ages equal the reference; at 0 the ages are null. The names are the newest 10, or all when fewer, ties by record and span number, with "n of m". (b) The three lists differ and equal the reference sets' newest 10 over both scopes; excluded spans set no embedding age. The text line states the three totals and two ages with the match too, and beside the absence it names both embedding lists: 50 names in both texts together. The release record holds exactly the spans named or cited. (c) Neither changes any number, age or name. (d) Before: that scope's numbers are null and `unknown`, the totals lower bounds of the other scope's, the text "at least". After: exact. (e) Each page states its own evaluation, and the publication refuses no page. (f) The list keeps its 10 names, and the answer is §10.10's recovery | Name every span; drop the total of a cut list; count only the named; oldest first; one list for two counts; count an excluded span as waiting; an unknown number as zero; the unknown scope left out without a lower bound; filtered or unreadable spans counted; the line only beside an absence; shorten the list to fit; named spans missing from the release record |
````

Now:

````text
| Q4-7 WAITING-1 | D4 §9.3, §10.3 to §10.5, §10.10, §13.1, §13.2, §24 R-46 (SC-16C8C-01) | The harness sets commit times and the evaluation clock, publishes per tier, and compares with a reference count over E0. Recall, `page_size` 1 and task allowance ample unless stated. **(a) Sizes.** One scope with 0, 1, 10, 11 and 300 readable spans waiting under both counts, some with one commit position; once 10,000. **(b) Different sets.** Two scopes, each with 12 spans that wait for indexing only and 12 others for embedding only, and one record whose original vector is published and whose rendering's is not; everything else published. Search with a match at each of the four classes, orientation by direct entry, and with none so that absence is stated. **(c) Hidden, filtered, withdrawn.** (b) with older and newer waiting spans the reader may not read; with older readable ones outside the plan's time filter; and with the caller's `read` in one scope withdrawn between evaluation and release commit, only spans of the other scope being named. **(d) Unknown.** (b) with a failpoint before one scope's numbers are established, that scope holding the oldest and the newest waiting spans; then before both scopes'. **(e) Continuing.** (b) with the candidate cap lowered by the harness, so that the search is asserted to reach a second window: E1 publishes one scope's spans between two calls; separately, A publishes a vector that enters the first window's proposals before its second page. **(f) Tight page.** The page builder is run on (b)'s one-item page and its structure measured; the class limits are then set so that this page with its margin is over every class's limit by less than the ten names of one list take | (a) At 10,000 each total, age and list is right, and the waiting part of the structure is larger than at 11 by the digits of its numbers only. The numbers and ages equal the reference; at 0 the ages are null. The names are the newest 10, or all when fewer, ties by record and span number, with "n of m". (b) Every page is delivered. The two lists differ and equal the reference sets' newest 10 over both scopes; the rendering's span counts under embedding. The text line states both totals and ages at every class, and beside the absence names the embedding list. The release record holds exactly the spans named or cited. (c) The first two change no number, age or name. After the withdrawal the released answer counts nothing of that scope. (d) That scope's numbers and ages are null and `unknown`, the totals are lower bounds, and the text says "at least" and that the scope is left out; with both unknown the text says "unknown" and states no age. (e) The page after E1's publication states the new numbers, ages and names over the whole plan and reproduces its window; the page after A's is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page still names 10 of each, and the answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}` | Name every span; drop the total of a cut list; count only the named; oldest first; one list for two counts; only original text's vectors counted; an unknown number as zero; the age or total of a partial set stated as whole; filtered or unreadable spans counted; counts kept after a withdrawal; the line only beside an absence, or missing at one class; numbers carried over from the first page; shorten the list to fit, which delivers (f)'s page; named spans missing from the release record |
````

### 1.84.6 C-10.5-10

Was:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding and of those excluded, each exact or `unknown`, and the age of the oldest waiting; it names at most 10 of each kind, the newest first, with "n of m"; it names n-gram-only languages | O4, T60, Q4-7 | covered | 1.82, 1.83: restated for D4 0.81 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````

Now:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding, each exact or `unknown`, and the age of the oldest counted; it names at most 10 of each kind, the newest first, with "n of m"; it names n-gram-only languages | O4, T60, Q4-7 | covered | 1.82 to 1.84: restated for D4 0.82 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````
