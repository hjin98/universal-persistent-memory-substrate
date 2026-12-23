# UPMS Evidence Specification, Change Map (Candidate 1.85 → 1.86)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 1.86 is bound with D4 0.84. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_85.md` | `9ffa278d443d422daab1372fda8f83a0729dfb327e2fc10fa2ef8c23a3968afe` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_86.md` | `b35a6ae43717bc7b1d665e4f93f55e5935e1d1f76359ab0050568df867c0e98a` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-083-01 to F-083-05 | Q4-8, C-10.5-10 |
| References | Front matter |

## Edits

### 1.86.1 title

Was:

````text
Slice 1a-core, Candidate 1.85

````

Now:

````text
Slice 1a-core, Candidate 1.86

````

### 1.86.2 revision 1.86

Was:

````text
F-MULTI also serves these two cases. Appendix B's counts are unchanged.

````

Now:

````text
F-MULTI also serves these two cases. Appendix B's counts are unchanged.

**Revision 1.86** is bound with D4 0.84 and answers the outside review of 1.85 (`UPMS_D4_0_83_Evidence_1_85_Independent_4_Sol_Review.md`, F-083-01 to -05): Q4-8's barrier part uses a scope that is only counted and also covers a recovery, its recovery part has two different offers, and part (g) takes an answer with neither item nor name. Appendix B's counts are unchanged.

````

### 1.86.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_85_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_86_Change_History.md`; for 1.55
````

### 1.86.4 bound with

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83.md` ("D4 §n")
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84.md` ("D4 §n")
````

### 1.86.5 Q4-8

Was:

````text
| Q4-8 WAITING-2 | D4 §10.3, §10.5, §10.10, §13.1, §13.2, §22, §24 R-46 (SC-16C8C-01) | As Q4-7; recall, with ample task allowance, unless stated. **(a) Record.** BASE with a match; then an answer that names waiting spans and has no item, no proposal and no excerpt. **(b) Read withdrawn before the commit.** BASE, where every named and cited span is in scope B and scope A adds the oldest; the caller's `read` in A is withdrawn between evaluation and release commit. **(c) The same for a recovery.** (b) with every class limit so low that the answer is the recovery envelope. **(d) Barrier after the commit.** One scope with 11 waiting spans; the oldest, which is not named, is deleted between the release commit and `begin_send`. **(e) Continuing.** BASE, `page_size` 1, the candidate cap lowered to 3 and 8 matching records, so that the first window has more than one page and a second window follows. In separate runs, between two calls: E1 publishes A's waiting spans, none of them matching; A publishes waiting vectors that enter no window's proposals; A publishes a vector that changes the proposals of the window being paged. **(f) Page size.** With the opaque tokens held fixed by the harness, BASE's one-item page is assembled, and every class limit is set to one token less than its structure | (a) The release record holds exactly the spans named or cited; the second answer has a record of its own, not a size-only entry. (b) The released answer was built twice and equals a fresh one without A. (c) The envelope's estimate and offered call equal those of a fresh request without A. (d) `begin_send` answers `release_revoked` and nothing is written. (e) After the first two publications the next page, and the first page of the second window, state the new numbers, ages and names over the whole plan, and the window is reproduced. After the third the page is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page names 10 under each count; the harness asserts that the same page with one name fewer fits. The answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}` | (a) Named spans missing from the record; a size-only entry for names without items. (b) Only released items checked. (c) The recovery not checked. (d) The right covers only the items' scopes and spans. (e) Either number carried over from the page before; only the rest of the plan counted in the second window. (f) The list shortened to fit |
````

Now:

````text
| Q4-8 WAITING-2 | D4 §10.3, §10.5, §10.10, §13.1, §13.2, §22, §24 R-46 (SC-16C8C-01) | As Q4-7; recall, with ample task allowance, unless stated. **(a) Record.** BASE with a match; then an answer that names waiting spans and has no item, no proposal and no excerpt. **(b) Read withdrawn before the commit.** BASE, where every named and cited span is in scope B and scope A adds the oldest; the caller's `read` in A is withdrawn between evaluation and release commit. **(c) The same for a recovery.** (b) at orientation, with the class limits set by the harness so that the one-item page fits at no class below decision basis with A counted, and fits at recall without A. **(d) Barrier after the commit.** (b)'s answer and (c)'s recovery, each with A's oldest span, which is counted and not named, deleted between the commit and `begin_send` instead of the withdrawal. **(e) Continuing.** BASE, `page_size` 1, the candidate cap lowered to 3 and 8 matching records, so that the first window has more than one page and a second window follows. In separate runs, between two calls: E1 publishes A's waiting spans, none of them matching; A publishes waiting vectors that change neither the proposals nor any route match of a window; A publishes a vector that changes the proposals of the window being paged. A waiting span stays before the second window's cursor. **(f) Page size.** With the opaque tokens held fixed by the harness, BASE's one-item page is assembled, and every class limit is set to one token less than its structure. **(g) Neither item nor name.** Two scopes and a time filter that admits no span; the caller's `read` in A is withdrawn before the commit | (a) The release record holds exactly the spans named or cited; the second answer has a record of its own, not a size-only entry. (b) The released answer was built twice and equals a fresh one without A. (c) Before the withdrawal the envelope offers decision basis; the released one offers recall, and its estimate and offered call mean the same as those of a fresh request without A. (d) Both times `begin_send` answers `release_revoked` and nothing is written. (e) After the first two publications the next page, and the first page of the second window, state the new numbers, ages and names over the whole plan, and the window is reproduced. After the third the page is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page names 10 under each count; the harness asserts that the same page with one name fewer fits. The answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}`. (g) The released answer commits a size-only entry and has no entry for A | (a) Named spans missing from the record; a size-only entry for names without items. (b) Only released items checked. (c) The recovery not checked. (d) The right covers only the scopes of the items and names; a recovery sent without a right. (e) Either number carried over from the page before; only the rest of the plan counted in the second window. (f) The list shortened to fit. (g) An answer with a size-only entry not checked |
````

### 1.86.6 C-10.5-10

Was:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding, each exact or `unknown`, and the age of the oldest counted; it names at most 10 of each kind, the newest first, with "n of m"; an answer that rests on these counts, a recovery included, is checked against every scope counted when it commits; it names n-gram-only languages | O4, T60, Q4-7, Q4-8 | covered | 1.82 to 1.85: restated for D4 0.83 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````

Now:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding, each exact or `unknown`, and the age of the oldest counted; it names at most 10 of each kind, the newest first, with "n of m"; every answer that rests on these counts, a recovery included, is checked against every scope counted when it commits, and is fenced by a barrier on any of them until it is sent; it names n-gram-only languages | O4, T60, Q4-7, Q4-8 | covered | 1.82 to 1.86: restated for D4 0.84 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````
