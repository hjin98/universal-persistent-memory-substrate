# UPMS Evidence Specification, Change Map (Candidate 1.84 → 1.85)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 1.85 is bound with D4 0.83. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_84.md` | `b7d058028c9466a467d1150f265d0c1131de301b2c88489d95b9e370d953b80d` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_85.md` | `9ffa278d443d422daab1372fda8f83a0729dfb327e2fc10fa2ef8c23a3968afe` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-082-01 to F-082-06 | Q4-7, new Q4-8, F-MULTI, C-10.5-10 |
| References | Front matter |

## Edits

### 1.85.1 title

Was:

````text
Slice 1a-core, Candidate 1.84

````

Now:

````text
Slice 1a-core, Candidate 1.85

````

### 1.85.2 revision 1.85

Was:

````text
Q4-7's cases force the state each one checks, and excluded spans are no longer counted apart. Appendix B's counts are unchanged.

````

Now:

````text
Q4-7's cases force the state each one checks, and excluded spans are no longer counted apart. Appendix B's counts are unchanged.

**Revision 1.85** is bound with D4 0.83 and answers the outside review of 1.84 (`UPMS_D4_0_82_Evidence_1_84_Independent_3_Sol_Review.md`, F-082-01 to -06): Q4-7 keeps the counts, names and text; new case Q4-8 takes release, continuation and page size; each part asserts its own precondition, and each mutant names the part that must fail. F-MULTI also serves these two cases. Appendix B's counts are unchanged.

````

### 1.85.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_84_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_85_Change_History.md`; for 1.55
````

### 1.85.4 bound with

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82.md` ("D4 §n")
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83.md` ("D4 §n")
````

### 1.85.5 F-MULTI

Was:

````text
| F-MULTI | A **fixture-only** extension beyond this slice's one-user, one-personal-scope contract: a second human principal and a second personal scope, created by the test harness through the canonical tables, used only by BK-4 to exercise refusals and per-scope review. Production still has exactly one human user and one personal scope (D4 §4.1, §5.2) |
````

Now:

````text
| F-MULTI | A **fixture-only** extension beyond this slice's one-user, one-personal-scope contract: a second human principal and a second personal scope, created by the test harness through the canonical tables, used only by BK-4 to exercise refusals and per-scope review, and by Q4-7 and Q4-8, which use the second scope alone, with an explicit grant to the caller. Production still has exactly one human user and one personal scope (D4 §4.1, §5.2) |
````

### 1.85.6 Q4-7 and Q4-8

Was:

````text
| Q4-7 WAITING-1 | D4 §9.3, §10.3 to §10.5, §10.10, §13.1, §13.2, §24 R-46 (SC-16C8C-01) | The harness sets commit times and the evaluation clock, publishes per tier, and compares with a reference count over E0. Recall, `page_size` 1 and task allowance ample unless stated. **(a) Sizes.** One scope with 0, 1, 10, 11 and 300 readable spans waiting under both counts, some with one commit position; once 10,000. **(b) Different sets.** Two scopes, each with 12 spans that wait for indexing only and 12 others for embedding only, and one record whose original vector is published and whose rendering's is not; everything else published. Search with a match at each of the four classes, orientation by direct entry, and with none so that absence is stated. **(c) Hidden, filtered, withdrawn.** (b) with older and newer waiting spans the reader may not read; with older readable ones outside the plan's time filter; and with the caller's `read` in one scope withdrawn between evaluation and release commit, only spans of the other scope being named. **(d) Unknown.** (b) with a failpoint before one scope's numbers are established, that scope holding the oldest and the newest waiting spans; then before both scopes'. **(e) Continuing.** (b) with the candidate cap lowered by the harness, so that the search is asserted to reach a second window: E1 publishes one scope's spans between two calls; separately, A publishes a vector that enters the first window's proposals before its second page. **(f) Tight page.** The page builder is run on (b)'s one-item page and its structure measured; the class limits are then set so that this page with its margin is over every class's limit by less than the ten names of one list take | (a) At 10,000 each total, age and list is right, and the waiting part of the structure is larger than at 11 by the digits of its numbers only. The numbers and ages equal the reference; at 0 the ages are null. The names are the newest 10, or all when fewer, ties by record and span number, with "n of m". (b) Every page is delivered. The two lists differ and equal the reference sets' newest 10 over both scopes; the rendering's span counts under embedding. The text line states both totals and ages at every class, and beside the absence names the embedding list. The release record holds exactly the spans named or cited. (c) The first two change no number, age or name. After the withdrawal the released answer counts nothing of that scope. (d) That scope's numbers and ages are null and `unknown`, the totals are lower bounds, and the text says "at least" and that the scope is left out; with both unknown the text says "unknown" and states no age. (e) The page after E1's publication states the new numbers, ages and names over the whole plan and reproduces its window; the page after A's is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page still names 10 of each, and the answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}` | Name every span; drop the total of a cut list; count only the named; oldest first; one list for two counts; only original text's vectors counted; an unknown number as zero; the age or total of a partial set stated as whole; filtered or unreadable spans counted; counts kept after a withdrawal; the line only beside an absence, or missing at one class; numbers carried over from the first page; shorten the list to fit, which delivers (f)'s page; named spans missing from the release record |
````

Now:

````text
| Q4-7 WAITING-1 | D4 §5.2, §9.3, §10.4, §10.5, §24 R-46 (SC-16C8C-01) | **Common to Q4-7 and Q4-8.** F-MULTI's two scopes, configuration 2, and a harness that sets commit times and the evaluation clock and publishes per tier. Before its oracle, each part asserts through the harness that the state it names was reached; a part that did not reach it fails. Each mutant is run against the part named with it and must fail there. Expected values come from a reference count over E0. **BASE:** each scope holds 12 spans that wait for indexing only and 12 others for embedding only, and one record whose original vector is published and whose rendering's is not; everything else is published. **(a) Sizes.** One scope with 0, 1, 10, 11 and 300 spans waiting under both counts, some with one commit position; then 9,989 more, all older than the newest 10 and newer than the oldest. **(b) Classes.** BASE with a match, at each of the four classes by direct entry, and through `upms_search` at orientation with a limit that the harness raises until one item fits. **(c) Absence.** BASE with A ready, the query's vector computed, and no match. **(d) Outside the population.** BASE with older and newer waiting spans that the caller may not read, and with older readable ones outside the plan's time filter; both searches complete. **(e) Unknown.** BASE, one scope also holding the oldest and the newest waiting spans of all, and a failpoint before that scope's numbers are established; before both scopes'; and after both are, by the work budget. Then the known scope with nothing waiting beside the unknown one. **(f) No processor.** BASE with one scope's `eligible_processors` empty | (a) Numbers, ages and names equal the reference: the newest 10, or all when fewer, ties by record and span number, "n of m"; at 0 the ages are null. From 300 to 10,289 the names and ages stay, and the waiting part of the answer differs only in its numbers. (b) The two lists differ and equal the reference; the rendering's span counts under embedding; the text line states both totals and ages in every run. (c) The line also names the embedding list with "10 of 26". (d) Nothing changes. (e) The unknown scope's numbers and ages are null and `unknown`. Totals, aggregate ages and names equal the reference **of the known scope alone**; the totals are lower bounds, and the text says "at least" and that a scope is left out. With both unknown the text says "unknown", with no age. Stopped after, every number is exact. The known zero stays 0, with a null age. (f) That scope's spans count, with the reason `processor_ineligible` in its entry and in the line | (a) Name every span; drop the total of a cut list; count only the named; oldest first. (b) One list for two counts; only original text's vectors counted; the line only beside an absence, or missing at one class, or at orientation through the session. (c) The cut not stated in the text. (d) Filtered or unreadable spans counted. (e) An unknown number as zero; the unknown scope's age or names used under a correct label; an established number turned unknown by a later stop. (f) The reason left out |
| Q4-8 WAITING-2 | D4 §10.3, §10.5, §10.10, §13.1, §13.2, §22, §24 R-46 (SC-16C8C-01) | As Q4-7; recall, with ample task allowance, unless stated. **(a) Record.** BASE with a match; then an answer that names waiting spans and has no item, no proposal and no excerpt. **(b) Read withdrawn before the commit.** BASE, where every named and cited span is in scope B and scope A adds the oldest; the caller's `read` in A is withdrawn between evaluation and release commit. **(c) The same for a recovery.** (b) with every class limit so low that the answer is the recovery envelope. **(d) Barrier after the commit.** One scope with 11 waiting spans; the oldest, which is not named, is deleted between the release commit and `begin_send`. **(e) Continuing.** BASE, `page_size` 1, the candidate cap lowered to 3 and 8 matching records, so that the first window has more than one page and a second window follows. In separate runs, between two calls: E1 publishes A's waiting spans, none of them matching; A publishes waiting vectors that enter no window's proposals; A publishes a vector that changes the proposals of the window being paged. **(f) Page size.** With the opaque tokens held fixed by the harness, BASE's one-item page is assembled, and every class limit is set to one token less than its structure | (a) The release record holds exactly the spans named or cited; the second answer has a record of its own, not a size-only entry. (b) The released answer was built twice and equals a fresh one without A. (c) The envelope's estimate and offered call equal those of a fresh request without A. (d) `begin_send` answers `release_revoked` and nothing is written. (e) After the first two publications the next page, and the first page of the second window, state the new numbers, ages and names over the whole plan, and the window is reproduced. After the third the page is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page names 10 under each count; the harness asserts that the same page with one name fewer fits. The answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}` | (a) Named spans missing from the record; a size-only entry for names without items. (b) Only released items checked. (c) The recovery not checked. (d) The right covers only the items' scopes and spans. (e) Either number carried over from the page before; only the rest of the plan counted in the second window. (f) The list shortened to fit |
````

### 1.85.7 §10.5 section row

Was:

````text
| §10.5 response and rendering | T160, T164, T165, CAP-1, O4, Q4-7 |
````

Now:

````text
| §10.5 response and rendering | T160, T164, T165, CAP-1, O4, Q4-7, Q4-8 |
````

### 1.85.8 C-10.5-10

Was:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding, each exact or `unknown`, and the age of the oldest counted; it names at most 10 of each kind, the newest first, with "n of m"; it names n-gram-only languages | O4, T60, Q4-7 | covered | 1.82 to 1.84: restated for D4 0.82 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````

Now:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding, each exact or `unknown`, and the age of the oldest counted; it names at most 10 of each kind, the newest first, with "n of m"; an answer that rests on these counts, a recovery included, is checked against every scope counted when it commits; it names n-gram-only languages | O4, T60, Q4-7, Q4-8 | covered | 1.82 to 1.85: restated for D4 0.83 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````
