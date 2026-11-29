# UPMS Evidence Specification, Change Map (Candidate 1.65 → 1.66)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.66 is bound with D4 0.64 and repairs Astra's independent round two (`UPMS_D4_0_63_Evidence_1_65_Independent_2_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65.md` | `0b58f7e8463245996c10b300190429b9f07f5397f84a1b27b03fc5e9a490412a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66.md` | `128036e6acdc893075b81a225796fc7017fe07edba684cd572355140b78d2812` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D462-01 | Q3-9 (l): a key offer's recovery is `upms_record_coordination{offer_ref, max_content, task_ref}`, re-delivering without a write and counting toward the second call's release; new row C-12.1-25; C-10.3-22 restated; Appendix B recounted |
| F-D463-01 | Q3-9 (j): four restore fixtures, (j1) to (j4), with outcomes derived from D4 0.64 §12.6, §14.6 and §14.7, replacing the retry-equivalence oracle; C-12.6-31 restated |
| F-D463-02 | Q3-9 (d): no deletion state changes on any page of either route; the schedule mutant names this origin |

## Edits

### 1.66.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.65

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.66

````

### 1.66.2 revision 1.66 note

Was:

````text
and it checks that a re-delivery commits no deletion, after a change and across a restore (F-D462-03).

Change maps:
````

Now:

````text
and it checks that a re-delivery commits no deletion, after a change and across a restore (F-D462-03).

**Revision 1.66** is bound with D4 0.64 and repairs Astra's independent round two (`UPMS_D4_0_63_Evidence_1_65_Independent_2_Astra_Review.md`, NO-PASS): Q3-9 (l) checks a key offer's recovery by `offer_ref` (SC-D462-01) and a new row C-12.1-25 covers it; (j) replaces its restore oracle by four fixtures with outcomes derived from D4 0.64 (F-D463-01); and (d) asserts that no deletion state changes on either route to a cancelled scheduled deletion's fresh preview (F-D463-02).

Change maps:
````

### 1.66.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66_Change_History.md`; for 1.55
````

### 1.66.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64.md` ("D4 §n")
````

### 1.66.5 Q3-9

Was:

````text
| Q3-9 RF-1 | D4 §10.3, §10.10, §12.1, §12.6, §19, §24 R-37, R-40 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j) The answer a retry of the preview's own request gets after that restore. (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with the offer's counts and no next call (D4 §10.10) | Copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; bound `explain_access`'s `task_ref` by characters only |

````

Now:

````text
| Q3-9 RF-1 | D4 §10.3, §10.10, §12.1, §12.6, §14.6, §14.7, §19, §24 R-37, R-40 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, each through its continuations to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it: (j1) after a proven restore, by its session kept and resumed with its new secret, the preview surviving; (j2) the same with the preview's result record missing since restore; (j3) the old session's old secret; (j4) after an unproven restore, before its scope's review. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row; then the offered call through its continuations; then the second call with `key_offer_ref` and `key_choice`; and `offer_ref` from another session, unknown, beside `kind` and beside `request_id`, each also with a foreign reference | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page; on every page of both routes, no deletion request, schedule or schedule state, barrier, result record or idempotency entry changes, only release records. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j1) The preview re-delivered under D4 §12.6's rules, its token only on its completing page; (j2) the refusal of an unknown reference; (j3) `unauthenticated` (D4 §14.7); (j4) `scope_contained` (D4 §14.6). (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with one call `upms_record_coordination{offer_ref, max_content, task_ref}` within the envelope, and not the second call; following it re-delivers the offer from its first page and writes no record; after its last page the second call is accepted; the foreign and unknown references are refused alike, and each pairing is `plan_invalid{reason: argument}` (D4 §10.10, §12.1) | Copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery, a cancelled scheduled deletion's fresh preview included; serve a `preview_ref` whose result record is missing since restore; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; write a record, or accept another session's `offer_ref`, on an offer's re-delivery; not count a re-delivered page toward the offer's release; bound `explain_access`'s `task_ref` by characters only |

````

### 1.66.6 counts

Was:

````text
covered 717, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 779.
````

Now:

````text
covered 718, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 780.
````

### 1.66.7 C-10.3-22

Was:

````text
| C-10.3-22 | Every other agent-facing result's next calls, of every kind, carry the request's `task_ref`; its recovery call fits the envelope with the reference at its bound, carries no continuation token and no argument list that varies in number, and starts at the first page: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access`, `get_history`, `get_evidence`, `get_context` and key offers; a key offer none of whose rows fits offers no call | Q3-9 | covered | D4 0.62 (D-199; R-37, R-40); was `partial` under D4 0.57 to 0.61, the defects routed (SC-I11AR7-01, F-I11AR7-01) |

````

Now:

````text
| C-10.3-22 | Every other agent-facing result's next calls, of every kind, carry the request's `task_ref`; its recovery call fits the envelope with the reference at its bound, carries no continuation token and no argument list that varies in number, and starts at the first page: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access`, `get_history`, `get_evidence`, `get_context` and key offers, whose recovery is a re-delivery by `offer_ref` | Q3-9 | covered | D4 0.62 (D-199; R-37, R-40); was `partial` under D4 0.57 to 0.61, the defects routed (SC-I11AR7-01, F-I11AR7-01) |

````

### 1.66.8 C-12.1-25

Was:

````text
| C-12.1-24 | Past-due commitment shows overdue; never closed by time | T55 | covered |  |

````

Now:

````text
| C-12.1-24 | Past-due commitment shows overdue; never closed by time | T55 | covered |  |
| C-12.1-25 | `record_coordination{offer_ref}` re-delivers a recorded key offer of the caller's session from its first page, writes no record, and its pages count toward the release the second call needs; another session's or an unknown reference is refused alike, and any other argument beside it is `plan_invalid{reason: argument}`, judged first | Q3-9 | covered | added for D4 0.64 |

````

### 1.66.9 C-12.6-31

Was:

````text
| C-12.6-31 | `delete_preview{preview_ref}` re-delivers a recorded preview of the caller's session from its first page; it adds no deletion request, schedule, barrier, result record or idempotency entry, is refused `preview_changed` when the preview no longer holds, and issues the confirmation token only on its completing page; another session's, another principal's, an unknown or a non-preview reference is refused alike, and `targets` or `request_id` beside it is `plan_invalid{reason: argument}`, judged first | Q3-9 | covered | added for D4 0.62; revised for D4 0.63 |

````

Now:

````text
| C-12.6-31 | `delete_preview{preview_ref}` re-delivers a recorded preview of the caller's session from its first page; it adds no deletion request, schedule, barrier, result record or idempotency entry, is refused `preview_changed` when the preview no longer holds, and issues the confirmation token only on its completing page; another session's, another principal's, an unknown or a non-preview reference is refused alike, and `targets` or `request_id` beside it is `plan_invalid{reason: argument}`, judged first; after a restore it is served only as its preview and session survive | Q3-9 | covered | added for D4 0.62; revised for D4 0.63 and 0.64 |

````
