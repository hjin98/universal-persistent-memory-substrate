# UPMS Evidence Specification, Change Map (Candidate 1.86 → 1.87)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 1.87 is bound with D4 0.85. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_86.md` | `b35a6ae43717bc7b1d665e4f93f55e5935e1d1f76359ab0050568df867c0e98a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_87.md` | `97b6bad8459c491674c56ac945c78d8f504f658689805c4d17010430e95e0e94` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-084-01 to F-084-04 | Q4-8, CM-8, C-10.5-10, C-13.1-7 |
| References | Front matter |

## Edits

### 1.87.1 title

Was:

````text
Slice 1a-core, Candidate 1.86

````

Now:

````text
Slice 1a-core, Candidate 1.87

````

### 1.87.2 revision 1.87

Was:

````text
and part (g) takes an answer with neither item nor name. Appendix B's counts are unchanged.

````

Now:

````text
and part (g) takes an answer with neither item nor name. Appendix B's counts are unchanged.

**Revision 1.87** is bound with D4 0.85 and answers the outside review of 1.86 (`UPMS_D4_0_84_Evidence_1_86_Independent_5_Sol_Review.md`, F-084-01 to -04): Q4-8 checks the release record, its charge, its fence and its control for each kind of `search` answer, and part (h) takes an estimate; CM-8, C-10.5-10 and C-13.1-7 follow. Appendix B's counts are unchanged.

````

### 1.87.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_86_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_87_Change_History.md`; for 1.55
````

### 1.87.4 bound with

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84.md` ("D4 §n")
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` ("D4 §n")
````

### 1.87.5 Q4-8

Was:

````text
| Q4-8 WAITING-2 | D4 §10.3, §10.5, §10.10, §13.1, §13.2, §22, §24 R-46 (SC-16C8C-01) | As Q4-7; recall, with ample task allowance, unless stated. **(a) Record.** BASE with a match; then an answer that names waiting spans and has no item, no proposal and no excerpt. **(b) Read withdrawn before the commit.** BASE, where every named and cited span is in scope B and scope A adds the oldest; the caller's `read` in A is withdrawn between evaluation and release commit. **(c) The same for a recovery.** (b) at orientation, with the class limits set by the harness so that the one-item page fits at no class below decision basis with A counted, and fits at recall without A. **(d) Barrier after the commit.** (b)'s answer and (c)'s recovery, each with A's oldest span, which is counted and not named, deleted between the commit and `begin_send` instead of the withdrawal. **(e) Continuing.** BASE, `page_size` 1, the candidate cap lowered to 3 and 8 matching records, so that the first window has more than one page and a second window follows. In separate runs, between two calls: E1 publishes A's waiting spans, none of them matching; A publishes waiting vectors that change neither the proposals nor any route match of a window; A publishes a vector that changes the proposals of the window being paged. A waiting span stays before the second window's cursor. **(f) Page size.** With the opaque tokens held fixed by the harness, BASE's one-item page is assembled, and every class limit is set to one token less than its structure. **(g) Neither item nor name.** Two scopes and a time filter that admits no span; the caller's `read` in A is withdrawn before the commit | (a) The release record holds exactly the spans named or cited; the second answer has a record of its own, not a size-only entry. (b) The released answer was built twice and equals a fresh one without A. (c) Before the withdrawal the envelope offers decision basis; the released one offers recall, and its estimate and offered call mean the same as those of a fresh request without A. (d) Both times `begin_send` answers `release_revoked` and nothing is written. (e) After the first two publications the next page, and the first page of the second window, state the new numbers, ages and names over the whole plan, and the window is reproduced. After the third the page is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page names 10 under each count; the harness asserts that the same page with one name fewer fits. The answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}`. (g) The released answer commits a size-only entry and has no entry for A | (a) Named spans missing from the record; a size-only entry for names without items. (b) Only released items checked. (c) The recovery not checked. (d) The right covers only the scopes of the items and names; a recovery sent without a right. (e) Either number carried over from the page before; only the rest of the plan counted in the second window. (f) The list shortened to fit. (g) An answer with a size-only entry not checked |
````

Now:

````text
| Q4-8 WAITING-2 | D4 §10.3, §10.5, §10.10, §13.1, §13.2, §22, §24 R-46 (SC-16C8C-01) | As Q4-7; recall, with ample task allowance, unless stated. **(a) Record.** BASE with a match; then an answer that names waiting spans and has no item, no proposal and no excerpt. **(b) Read withdrawn before the commit.** BASE, where every named and cited span is in scope B and scope A adds the oldest; the caller's `read` in A is withdrawn between evaluation and release commit; once with A's numbers established and once with them unknown. **(c) The same for a recovery.** (b) at orientation, with the class limits set by the harness so that the one-item page fits at no class below decision basis with A counted, and fits at recall without A. **(d) Barrier after the commit.** The answers of (b), (c), (f), (g) and (h), each without the withdrawal, and with a span of A that is not named deleted between the commit and `begin_send`; in (b) and (c) it is A's oldest, which is counted. **(e) Continuing.** BASE, `page_size` 1, the candidate cap lowered to 3 and 8 matching records, so that the first window has more than one page and a second window follows. In separate runs, between two calls: E1 publishes A's waiting spans, none of them matching; A publishes waiting vectors that change neither the proposals nor any route match of a window; A publishes a vector that changes the proposals of the window being paged. A waiting span stays before the second window's cursor. **(f) Page size.** With the opaque tokens held fixed by the harness, BASE's one-item page is assembled, and every class limit is set to one token less than its structure. **(g) Neither item nor name.** Two scopes and a time filter that admits no span; the caller's `read` in A is withdrawn before the commit. Then, without the withdrawal, two such pages at once with a task allowance that holds one. **(h) Estimate.** A decision-basis plan over BASE whose estimate exceeds the remaining task budget; the caller's `read` in A is withdrawn between the estimate and the commit | (a) The release record holds exactly the spans named or cited; so does that of the second answer. (b) The released answer was built twice and equals a fresh one without A. (c) Before the withdrawal the envelope offers decision basis; the released one offers recall, and its estimate and offered call mean the same as those of a fresh request without A. (d) Each time `begin_send` answers `release_revoked`, nothing is written, and the answer's release record has the `revoked` control. (e) After the first two publications the next page, and the first page of the second window, state the new numbers, ages and names over the whole plan, and the window is reproduced. After the third the page is refused `position_unsatisfied{reason: search_projection_changed}`. (f) The assembled page names 10 under each count; the harness asserts that the same page with one name fewer fits. The answer is the envelope alone with `recovery_unavailable{reason: page_over_limits}`. (g) The released answer has no entry for A. Its release record holds no span, and its sizes equal those of the delivered texts, as CM-5 counts them; of the two pages one is delivered, and the allowance falls by its `G_ref`. (h) The released `escalation_required` states the estimate of a fresh request without A | (a) Named spans missing from the record; a size-only entry for names without items. (b) Only released items checked; only scopes with an established number checked. (c) The recovery not checked. (d) The right covers only the scopes of the items and names; any one of the five sent without a right, or its record left without the control. (e) Either number carried over from the page before; only the rest of the plan counted in the second window. (f) The list shortened to fit. (g) An answer without a named span not checked, or its structure not drawn down. (h) The estimate not checked |
````

### 1.87.6 C-10.5-10

Was:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding, each exact or `unknown`, and the age of the oldest counted; it names at most 10 of each kind, the newest first, with "n of m"; every answer that rests on these counts, a recovery included, is checked against every scope counted when it commits, and is fenced by a barrier on any of them until it is sent; it names n-gram-only languages | O4, T60, Q4-7, Q4-8 | covered | 1.82 to 1.86: restated for D4 0.84 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````

Now:

````text
| C-10.5-10 | `processing.unprocessed` states, per scope, the numbers of spans waiting for indexing and for embedding, each exact or `unknown`, and the age of the oldest counted; it names at most 10 of each kind, the newest first, with "n of m"; every `search` answer that rests on the eligible population, a recovery or an estimate included, commits a release record, is checked then against every effective scope, and is fenced by a barrier on any of them until it is sent; it names n-gram-only languages | O4, T60, Q4-7, Q4-8 | covered | 1.82 to 1.87: restated for D4 0.85 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````

### 1.87.7 CM-8

Was:

````text
| CM-8 ORDER-1 | D4 §13.1, §6.2 | A write acknowledgement and an envelope-only response at a spent allowance: (a) with `account.hold_commit` stalling the size-only entry; (b) with `account.before_commit` failing it; then a retry of the same write | (a) the transport tap sees nothing for that call until the entry commits; (b) the caller gets `release_unavailable` and nothing else, the write's recorded outcome and result record are unchanged, and the retry returns the acknowledgement with its entry committed before send | Accounting appended after the write to the transport; a failed entry that changes the outcome |
````

Now:

````text
| CM-8 ORDER-1 | D4 §13.1, §6.2 | A write acknowledgement and an envelope-only response of a read other than `search` at a spent allowance: (a) with `account.hold_commit` stalling the size-only entry; (b) with `account.before_commit` failing it; then a retry of the same write | (a) the transport tap sees nothing for that call until the entry commits; (b) the caller gets `release_unavailable` and nothing else, the write's recorded outcome and result record are unchanged, and the retry returns the acknowledgement with its entry committed before send | Accounting appended after the write to the transport; a failed entry that changes the outcome |
````

### 1.87.8 C-13.1-7

Was:

````text
| C-13.1-7 | A response without memory content commits a size-only accounting entry with its `E_ref`, before send | CM-8, CM-5, CM-1 | covered | D4 0.11; order discriminated by CM-8 |
````

Now:

````text
| C-13.1-7 | A response without memory content, other than a `search` answer under §10.5, commits a size-only accounting entry with its `E_ref`, before send | CM-8, CM-5, CM-1, Q4-8 | covered | D4 0.11; order discriminated by CM-8 |
````
