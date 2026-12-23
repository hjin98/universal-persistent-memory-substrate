# UPMS Evidence Specification, Change Map (Candidate 1.87 → 1.88)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 1.88 is bound with the unchanged D4 0.85. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_87.md` | `97b6bad8459c491674c56ac945c78d8f504f658689805c4d17010430e95e0e94` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_88.md` | `96e0c57ac4e9e9601aaa5ae851be4e31b1cb9e506c66a9fc5c1cb229ad4acc0f` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-085-01 | Q4-8 (h) |
| F-085-02 | Q4-8 (d) |
| F-085-03 | Q4-8 (g) |
| F-085-04 | CM-8 |
| F-085-05 | Left to the implementation of Q4-8, as the review allows |
| References | Front matter |

## Edits

### 1.88.1 title

Was:

````text
Slice 1a-core, Candidate 1.87

````

Now:

````text
Slice 1a-core, Candidate 1.88

````

### 1.88.2 revision 1.88

Was:

````text
CM-8, C-10.5-10 and C-13.1-7 follow. Appendix B's counts are unchanged.

````

Now:

````text
CM-8, C-10.5-10 and C-13.1-7 follow. Appendix B's counts are unchanged.

**Revision 1.88** answers the outside review of 1.87 (`UPMS_D4_0_85_Evidence_1_87_Independent_6_Sol_Review.md`, F-085-01 to -04), which passed D4 0.85: Q4-8 (d), (g) and (h) force the states that their mutants need, and CM-8 also takes a refused `search`. It is bound with the unchanged D4 0.85 and takes the place of 1.87 where that text names it. Appendix B's counts are unchanged.

````

### 1.88.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_87_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_88_Change_History.md`; for 1.55
````

### 1.88.4 CM-8

Was:

````text
| CM-8 ORDER-1 | D4 §13.1, §6.2 | A write acknowledgement and an envelope-only response of a read other than `search` at a spent allowance: (a) with `account.hold_commit` stalling the size-only entry; (b) with `account.before_commit` failing it; then a retry of the same write | (a) the transport tap sees nothing for that call until the entry commits; (b) the caller gets `release_unavailable` and nothing else, the write's recorded outcome and result record are unchanged, and the retry returns the acknowledgement with its entry committed before send | Accounting appended after the write to the transport; a failed entry that changes the outcome |
````

Now:

````text
| CM-8 ORDER-1 | D4 §13.1, §6.2 | A write acknowledgement, an envelope-only response of a read other than `search` at a spent allowance, and a new `search` without `query_text`, which is refused: (a) with `account.hold_commit` stalling the size-only entry; (b) with `account.before_commit` failing it; then a retry of the same write | (a) the transport tap sees nothing for that call until the entry commits; (b) the caller gets `release_unavailable` and nothing else, the write's recorded outcome and result record are unchanged, and the retry returns the acknowledgement with its entry committed before send | Accounting appended after the write to the transport; a failed entry that changes the outcome |
````

### 1.88.5 Q4-8

Was:

````text
| Q4-8 WAITING-2 | D4 §10.3, §10.5, §10.10, §13.1, §13.2, §22, §24 R-46 (SC-16C8C-01) | As Q4-7; recall, with ample task allowance, unless stated. **(a) Record.** BASE with a match; then an answer that names waiting spans and has no item, no proposal and no excerpt. **(b) Read withdrawn before the commit.** BASE, where every named and cited span is in scope B and scope A adds the oldest; the caller's `read` in A is withdrawn between evaluation and release commit; once with A's numbers established and once with them unknown. **(c) The same for a recovery.** (b) at orientation, with the class limits set by the harness so that the one-item page fits at no class below decision basis with A counted, and fits at recall without A. **(d) Barrier after the commit.** The answers of (b), (c), (f), (g) and (h), each without the withdrawal, and with a span of A that is not named deleted between the commit and `begin_send`; in (b) and (c) it is A's oldest, which is counted. **(e) Continuing.** BASE, `page_size` 1, the candidate cap lowered to 3 and 8 matching records, so that the first window has more than one page and a second window follows. In separate runs, between two calls: E1 publishes A's waiting spans, none of them matching; A publishes waiting vectors that change neither the proposals nor any route match of a window; A publishes a vector that changes the proposals of the window being paged. A waiting span stays before the second window's cursor. **(f) Page size.** With the opaque tokens held fixed by the harness, BASE's one-item page is assembled, and every class limit is set to one token less than its structure. **(g) Neither item nor name.** Two scopes and a time filter that admits no span; the caller's `read` in A is withdrawn before the commit. Then, without the withdrawal, two such pages at once with a task allowance that holds one. **(h) Estimate.** A decision-basis plan over BASE whose estimate exceeds the remaining task budget; the caller's `read` in A is withdrawn between the estimate and the commit | (a) The release record holds exactly the spans named or cited; so does that of the second answer. (b) The released answer was built twice and equals a fresh one without A. (c) Before the withdrawal the envelope offers decision basis; the released one offers recall, and its estimate and offered call mean the same as those of a fresh request without A. (d) Each time `begin_send` answers `release_revoked`, nothing is written, and the answer's release record has the `revoked` control. (e) After the first two publications the next page, and the first page of the second window, state the new numbers, ages and names over the whole plan, and the window is reproduced. After the third the page is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page names 10 under each count; the harness asserts that the same page with one name fewer fits. The answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}`. (g) The released answer has no entry for A. Its release record holds no span, and its sizes equal those of the delivered texts, as CM-5 counts them; of the two pages one is delivered, and the allowance falls by its `G_ref`. (h) The released `escalation_required` states the estimate of a fresh request without A | (a) Named spans missing from the record; a size-only entry for names without items. (b) Only released items checked; only scopes with an established number checked. (c) The recovery not checked. (d) The right covers only the scopes of the items and names; any one of the five sent without a right, or its record left without the control. (e) Either number carried over from the page before; only the rest of the plan counted in the second window. (f) The list shortened to fit. (g) An answer without a named span not checked, or its structure not drawn down. (h) The estimate not checked |
````

Now:

````text
| Q4-8 WAITING-2 | D4 §10.3, §10.5, §10.10, §13.1, §13.2, §22, §24 R-46 (SC-16C8C-01) | As Q4-7; recall, with ample task allowance, unless stated. **(a) Record.** BASE with a match; then an answer that names waiting spans and has no item, no proposal and no excerpt. **(b) Read withdrawn before the commit.** BASE, where every named and cited span is in scope B and scope A adds the oldest; the caller's `read` in A is withdrawn between evaluation and release commit; once with A's numbers established and once with them unknown. **(c) The same for a recovery.** (b) at orientation, with the class limits set by the harness so that the one-item page fits at no class below decision basis with A counted, and fits at recall without A. **(d) Barrier after the commit.** The answers of (b), (c), (f), (g) and (h), each without the withdrawal, and with a span of A that is not named deleted between the commit and `begin_send`; in (b) and (c) it is A's oldest, which is counted; and (b)'s answer once more with A's numbers unknown. **(e) Continuing.** BASE, `page_size` 1, the candidate cap lowered to 3 and 8 matching records, so that the first window has more than one page and a second window follows. In separate runs, between two calls: E1 publishes A's waiting spans, none of them matching; A publishes waiting vectors that change neither the proposals nor any route match of a window; A publishes a vector that changes the proposals of the window being paged. A waiting span stays before the second window's cursor. **(f) Page size.** With the opaque tokens held fixed by the harness, BASE's one-item page is assembled, and every class limit is set to one token less than its structure. **(g) Neither item nor name.** Two scopes and a time filter that admits no span; the caller's `read` in A is withdrawn before the commit. Then, without the withdrawal, two such pages at once with a task allowance that holds one; and one such page with the daemon killed after each transaction that the call commits, in separate runs. **(h) Estimate.** A decision-basis plan over BASE whose estimate exceeds the remaining task budget with A and without it, the two stated estimates being different; the caller's `read` in A is withdrawn between the estimate and the commit | (a) The release record holds exactly the spans named or cited; so does that of the second answer. (b) The released answer was built twice and equals a fresh one without A. (c) Before the withdrawal the envelope offers decision basis; the released one offers recall, and its estimate and offered call mean the same as those of a fresh request without A. (d) Each time `begin_send` answers `release_revoked`, nothing is written, and the answer's release record has the `revoked` control. (e) After the first two publications the next page, and the first page of the second window, state the new numbers, ages and names over the whole plan, and the window is reproduced. After the third the page is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page names 10 under each count; the harness asserts that the same page with one name fewer fits. The answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}`. (g) The released answer has no entry for A. Its release record holds no span, and its sizes equal those of the delivered texts, as CM-5 counts them; of the two pages one is delivered, and the allowance falls by its `G_ref`; after each kill the release record and its draw-down both exist, or neither does. (h) The released `escalation_required` states the estimate of a fresh request without A, and not the one with A | (a) Named spans missing from the record; a size-only entry for names without items. (b) Only released items checked; only scopes with an established number checked. (c) The recovery not checked. (d) The right covers only the scopes of the items and names; any one of the five sent without a right, or its record left without the control; a scope with unknown numbers left out of the right. (e) Either number carried over from the page before; only the rest of the plan counted in the second window. (f) The list shortened to fit. (g) An answer without a named span not checked, or its structure not drawn down, or drawn down in another transaction than the record's. (h) The estimate not checked |
````
