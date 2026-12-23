# UPMS Evidence Specification, Change Map (Candidate 1.81 → 1.82)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 1.82 is bound with D4 0.80. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81.md` | `48a8a37539651fa5485e195cd62c938b6b1c731c0dd3dd29f3e1698ac85bb0ec` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_82.md` | `fd79c38eac688e9c7f1964e808ff29b496a6a7fc51aab44ac41adce48766d165` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-16C8C-01 | Q4-7; Q4-4, C-10.4-4 and C-10.5-10 restated |
| References | Front matter |

## Edits

### 1.82.1 title

Was:

````text
Slice 1a-core, Candidate 1.81

````

Now:

````text
Slice 1a-core, Candidate 1.82

````

### 1.82.2 revision 1.82

Was:

````text
since its cells could not be filled from the study's 100 development episodes. Appendix B's counts are unchanged.

````

Now:

````text
since its cells could not be filled from the study's 100 development episodes. Appendix B's counts are unchanged.

**Revision 1.82** is bound with D4 0.80: §4.15 gains case Q4-7 for the waiting spans of a `search` answer (SC-16C8C-01), and C-10.4-4, C-10.5-10 and Q4-4 are restated. Appendix B's counts are unchanged.

````

### 1.82.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_82_Change_History.md`; for 1.55
````

### 1.82.4 date

Was:

````text
**Date:** 3 December 2026

````

Now:

````text
**Date:** 22 December 2026

````

### 1.82.5 bound with

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79.md` ("D4 §n")
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80.md` ("D4 §n")
````

### 1.82.6 Q4-4

Was:

````text
The first empty result states absence and names the unembedded span; the second states none
````

Now:

````text
The first empty result states absence and reports the one unembedded span, named (D4 §10.5); the second states none
````

### 1.82.7 Q4-7

Was:

````text
| Q4-6 SMALL-RULES | D4 §9.2, §12.1, §12.6, §16, §18 (B7, B8, B13, B16, A10) | Offer a label and then abandon the offer; search a text. After each, scan every table, file, log and cache for the text and for its vector. Ask for a new key equal to one the caller cannot read. Between a preview and its confirmation, add a note the requester cannot read that cites the target. At quota, retract one record, redact another, and correct a third with a replacement; correct the third again after the quota is raised. Ask for `upms rebuild` with the queue saturated | No vector is retained. The query text is in its encrypted plan and nowhere else, and the abandoned label is at most in the encrypted record of its offer. The duplicate is refused and discloses nothing else. The confirmation succeeds. The retraction and the redaction proceed. The correction is refused `quota_exceeded` with the old text still served and nothing logged, and it succeeds after the quota is raised. `processing_deferred`, and nothing starts | The label's vector retained, or its text outside its offer's record; a hidden dependent refusing the confirmation; the old text withheld by a refused correction; a correction exempt from the quota |

````

Now:

````text
| Q4-6 SMALL-RULES | D4 §9.2, §12.1, §12.6, §16, §18 (B7, B8, B13, B16, A10) | Offer a label and then abandon the offer; search a text. After each, scan every table, file, log and cache for the text and for its vector. Ask for a new key equal to one the caller cannot read. Between a preview and its confirmation, add a note the requester cannot read that cites the target. At quota, retract one record, redact another, and correct a third with a replacement; correct the third again after the quota is raised. Ask for `upms rebuild` with the queue saturated | No vector is retained. The query text is in its encrypted plan and nowhere else, and the abandoned label is at most in the encrypted record of its offer. The duplicate is refused and discloses nothing else. The confirmation succeeds. The retraction and the redaction proceed. The correction is refused `quota_exceeded` with the old text still served and nothing logged, and it succeeds after the quota is raised. `processing_deferred`, and nothing starts | The label's vector retained, or its text outside its offer's record; a hidden dependent refusing the confirmation; the old text withheld by a refused correction; a correction exempt from the quota |
| Q4-7 WAITING-1 | D4 §9.2, §10.4, §10.5, §10.10, §24 R-46 (SC-16C8C-01) | In one scope and then in two, with commit times set by the harness: 0, 1, 10, 11 and 300 readable spans not yet indexed and not yet embedded, one older span excluded from embedding for its length, and beside them waiting spans the reader may not read. Once, 10,000 waiting spans. At each, `search` at recall and at decision basis, `page_size` 1 and default, with a match and with none, the task allowance ample; and with one scope's waiting spans not established | Every answer is served: none states `recovery_unavailable{page_over_limits}`. Each total equals the reference count by scope and reason, and each age the reference commit's. The names are the newest 10, or all when there are fewer, with "n of m" stated; the excluded span is counted apart and sets no age. The list is the same at both classes and both page sizes. The unreadable spans change no number, age or name. The unestablished total is stated as not evaluated. Beside the absence the text states the numbers, the age and the names. The release record holds the named spans and none only counted | Name every span; drop the total of a cut list; count only the named spans; oldest first; count the excluded span as waiting; state an unestablished total as zero; shorten the list to fit the page; count unreadable spans |

````

### 1.82.8 C-10.4-4

Was:

````text
| C-10.4-4 | Spans not yet embedded do not withhold the absence statement and are named beside it; a query that could not be embedded withholds it | Q4-4 | covered | added for D4 0.70 (D-205) |

````

Now:

````text
| C-10.4-4 | Spans not yet embedded do not withhold the absence statement and are reported beside it as §10.5 states; a query that could not be embedded withholds it | Q4-4, Q4-7 | covered | added for D4 0.70 (D-205); 1.82: restated for D4 0.80 |

````

### 1.82.9 C-10.5-10

Was:

````text
| C-10.5-10 | `processing.unprocessed` names unindexed spans and n-gram-only languages | O4, T60 | covered |  |
````

Now:

````text
| C-10.5-10 | `processing.unprocessed` states the exact number of waiting spans by scope and reason and the age of the oldest, names at most 10 per reason, the newest first, with "n of m", and names n-gram-only languages | O4, T60, Q4-7 | covered | 1.82: restated for D4 0.80 (SC-16C8C-01); it was "names unindexed spans and n-gram-only languages" |
````

### 1.82.10 section table

Was:

````text
| §10.5 response and rendering | T160, T164, T165, CAP-1, O4 |
````

Now:

````text
| §10.5 response and rendering | T160, T164, T165, CAP-1, O4, Q4-7 |
````
