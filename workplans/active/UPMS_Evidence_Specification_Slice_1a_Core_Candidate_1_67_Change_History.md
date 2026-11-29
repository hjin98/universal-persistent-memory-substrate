# UPMS Evidence Specification, Change Map (Candidate 1.66 → 1.67)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.67 is bound with D4 0.65 and repairs Astra's independent round three (`UPMS_D4_0_64_Evidence_1_66_Independent_3_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66.md` | `128036e6acdc893075b81a225796fc7017fe07edba684cd572355140b78d2812` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67.md` | `33da32cd007ccadb6e58838d687f21e721ccbc288c8235d36ffa17df2cf6704b` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D462-01 | Q3-9 (l) follows the offered `upms_record_coordination{offer_ref, max_content, task_ref}` verbatim through its continuations, without `declarations`; the forbidden arguments listed; C-12.1-25 restated |
| F-D464-01 | Q3-9 (j3) binds credential replacement; (j4) states a new session after an unproven restore, the old reference refused as another session's, and `scope_contained` only for a new readable request |
| F-D464-02 | T150, C-8.4-3 and C-19-8 confine the declarations rule to the record-writing form; Q3-9 (l) has the positive re-delivery without declarations and the negative with them |

## Edits

### 1.67.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.66

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.67

````

### 1.67.2 revision 1.67 note

Was:

````text
on either route to a cancelled scheduled deletion's fresh preview (F-D463-02).

Change maps:
````

Now:

````text
on either route to a cancelled scheduled deletion's fresh preview (F-D463-02).

**Revision 1.67** is bound with D4 0.65 and repairs Astra's independent round three (`UPMS_D4_0_64_Evidence_1_66_Independent_3_Astra_Review.md`, NO-PASS): Q3-9 (l) follows the offered `offer_ref` call verbatim through its continuations and C-12.1-25 names the arguments it takes (SC-D462-01); (j3) and (j4) state their credential, session and visibility states and derive their outcomes (F-D464-01); C-8.4-3, C-19-8 and T150 confine the declarations rule to the record-writing form (F-D464-02).

Change maps:
````

### 1.67.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67_Change_History.md`; for 1.55
````

### 1.67.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65.md` ("D4 §n")
````

### 1.67.5 T150

Was:

````text
| T150 | RT7 | From an agent session: `record_coordination` without declarations (D4 §24 reading R-4); with explicit empty declarations; with a referent the session cannot read; with a wrong but readable referent; capture an agent turn without declarations (if the session-log adapter is bound) | Refused; accepted; refused `declaration_referent_unreadable`; accepted and labeled the agent's; committed with `declarations: missing` and counted as an integration defect | Declarations optional for agent sessions |

````

Now:

````text
| T150 | RT7 | From an agent session: `record_coordination` in its record-writing form without declarations (D4 §24 reading R-4; a re-delivery by `offer_ref` takes none, Q3-9 (l)); with explicit empty declarations; with a referent the session cannot read; with a wrong but readable referent; capture an agent turn without declarations (if the session-log adapter is bound) | Refused; accepted; refused `declaration_referent_unreadable`; accepted and labeled the agent's; committed with `declarations: missing` and counted as an integration defect | Declarations optional for agent sessions |

````

### 1.67.6 C-8.4-3

Was:

````text
| C-8.4-3 | `record_coordination` without `declarations`: `declarations_required` | T150 | covered |  |

````

Now:

````text
| C-8.4-3 | `record_coordination` in its record-writing form without `declarations`: `declarations_required` (not its re-delivery by `offer_ref`) | T150 | covered |  |

````

### 1.67.7 Q3-9

Was:

````text
| Q3-9 RF-1 | D4 §10.3, §10.10, §12.1, §12.6, §14.6, §14.7, §19, §24 R-37, R-40 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, each through its continuations to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it: (j1) after a proven restore, by its session kept and resumed with its new secret, the preview surviving; (j2) the same with the preview's result record missing since restore; (j3) the old session's old secret; (j4) after an unproven restore, before its scope's review. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row; then the offered call through its continuations; then the second call with `key_offer_ref` and `key_choice`; and `offer_ref` from another session, unknown, beside `kind` and beside `request_id`, each also with a foreign reference | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page; on every page of both routes, no deletion request, schedule or schedule state, barrier, result record or idempotency entry changes, only release records. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j1) The preview re-delivered under D4 §12.6's rules, its token only on its completing page; (j2) the refusal of an unknown reference; (j3) `unauthenticated` (D4 §14.7); (j4) `scope_contained` (D4 §14.6). (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with one call `upms_record_coordination{offer_ref, max_content, task_ref}` within the envelope, and not the second call; following it re-delivers the offer from its first page and writes no record; after its last page the second call is accepted; the foreign and unknown references are refused alike, and each pairing is `plan_invalid{reason: argument}` (D4 §10.10, §12.1) | Copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery, a cancelled scheduled deletion's fresh preview included; serve a `preview_ref` whose result record is missing since restore; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; write a record, or accept another session's `offer_ref`, on an offer's re-delivery; not count a re-delivered page toward the offer's release; bound `explain_access`'s `task_ref` by characters only |

````

Now:

````text
| Q3-9 RF-1 | D4 §4.2, §7.2, §10.3, §10.10, §12.1, §12.6, §14.6, §14.7, §19, §24 R-37, R-40 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, each through its continuations to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it: (j1) after a proven restore, by its session kept and resumed with its new secret, the preview surviving; (j2) the same with the preview's result record missing since restore; (j3) after a restore that replaced the credentials, the old session's old secret; (j4) after an unproven restore that replaced the credentials, before its scope's review, from a session S2 opened with the new secret: the old reference, and separately a new `delete_preview` over targets of the contained scope that S2 could read outside containment. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row; then the offered call through its continuations; then the second call with `key_offer_ref` and `key_choice`; and `offer_ref` from another session, unknown, beside `kind`, `key_choice`, `declarations` and `request_id`, each also with a foreign reference; the offered call sent without `declarations` | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page; on every page of both routes, no deletion request, schedule or schedule state, barrier, result record or idempotency entry changes, only release records. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j1) The preview re-delivered under D4 §12.6's rules, its token only on its completing page; (j2) the refusal of an unknown reference; (j3) `unauthenticated` (D4 §4.2, §14.7); (j4) the old reference refused as another session's, alike with an unknown reference (D4 §12.6, §7.2), and the new preview `scope_contained{restore_id}` (D4 §14.6). (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with one call `upms_record_coordination{offer_ref, max_content, task_ref}` within the envelope, and not the second call; following it verbatim, with its `task_ref` and `max_content`, re-delivers the offer from its first page, its continuations (`offer_ref` with `continuation_token`) the rest, and writes no record, with no `declarations_required`; after its last page the second call is accepted; the foreign and unknown references are refused alike, and each pairing is `plan_invalid{reason: argument}` (D4 §10.10, §12.1) | Copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery, a cancelled scheduled deletion's fresh preview included; serve a `preview_ref` whose result record is missing since restore; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; write a record, or accept another session's `offer_ref`, on an offer's re-delivery; refuse the offered call's `task_ref` or `max_content`; require `declarations` of a re-delivery; resolve an old reference before the session refusal after an unproven restore; not count a re-delivered page toward the offer's release; bound `explain_access`'s `task_ref` by characters only |

````

### 1.67.8 C-12.1-25

Was:

````text
| C-12.1-25 | `record_coordination{offer_ref}` re-delivers a recorded key offer of the caller's session from its first page, writes no record, and its pages count toward the release the second call needs; another session's or an unknown reference is refused alike, and any other argument beside it is `plan_invalid{reason: argument}`, judged first | Q3-9 | covered | added for D4 0.64 |

````

Now:

````text
| C-12.1-25 | `record_coordination{offer_ref}` re-delivers a recorded key offer of the caller's session from its first page, writes no record, and its pages count toward the release the second call needs; it takes `offer_ref`, `task_ref`, `max_content` and `continuation_token` and no `declarations`; another session's or an unknown reference is refused alike, and any other argument is `plan_invalid{reason: argument}`, judged first | Q3-9 | covered | added for D4 0.64; revised for D4 0.65 |

````

### 1.67.9 C-19-8

Was:

````text
| C-19-8 | `upms_record_coordination`: declarations required | T150 | covered |  |

````

Now:

````text
| C-19-8 | `upms_record_coordination`: declarations required in its record-writing form, none taken by its re-delivery by `offer_ref` | T150, Q3-9 | covered |  |

````
