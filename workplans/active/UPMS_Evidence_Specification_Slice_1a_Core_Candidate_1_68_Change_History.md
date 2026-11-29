# UPMS Evidence Specification, Change Map (Candidate 1.67 → 1.68)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.68 is bound with D4 0.66 and repairs Astra's independent round four (`UPMS_D4_0_65_Evidence_1_67_Independent_4_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67.md` | `33da32cd007ccadb6e58838d687f21e721ccbc288c8235d36ffa17df2cf6704b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_68.md` | `039c60e03b515cae0bd24f47256eeeaff6d0a385f97732bdcc32fcace7906b6c` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-D465-01 | Q3-9 (m) zero `max_content` with allowance for five operations; (n) terminal states for the overview, its coverage, `search` and `discover`; four mutants; new row C-10.10-21; Appendix B recounted |

## Edits

### 1.68.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.67

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.68

````

### 1.68.2 revision 1.68 note

Was:

````text
the declarations rule to the record-writing form (F-D464-02).

Change maps:
````

Now:

````text
the declarations rule to the record-writing form (F-D464-02).

**Revision 1.68** is bound with D4 0.66 and repairs Astra's independent round four (`UPMS_D4_0_65_Evidence_1_67_Independent_4_Astra_Review.md`, NO-PASS): Q3-9 (m) checks that a zero `max_content` still gets its recovery, and (n) that a terminal answer states `recovery_unavailable` with its reason and keeps its coverage; a new row C-10.10-21 covers them (F-D465-01).

Change maps:
````

### 1.68.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_68_Change_History.md`; for 1.55
````

### 1.68.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_66.md` ("D4 §n")
````

### 1.68.5 Q3-9

Was:

````text
| Q3-9 RF-1 | D4 §4.2, §7.2, §10.3, §10.10, §12.1, §12.6, §14.6, §14.7, §19, §24 R-37, R-40 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, each through its continuations to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it: (j1) after a proven restore, by its session kept and resumed with its new secret, the preview surviving; (j2) the same with the preview's result record missing since restore; (j3) after a restore that replaced the credentials, the old session's old secret; (j4) after an unproven restore that replaced the credentials, before its scope's review, from a session S2 opened with the new secret: the old reference, and separately a new `delete_preview` over targets of the contained scope that S2 could read outside containment. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row; then the offered call through its continuations; then the second call with `key_offer_ref` and `key_choice`; and `offer_ref` from another session, unknown, beside `kind`, `key_choice`, `declarations` and `request_id`, each also with a foreign reference; the offered call sent without `declarations` | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page; on every page of both routes, no deletion request, schedule or schedule state, barrier, result record or idempotency entry changes, only release records. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j1) The preview re-delivered under D4 §12.6's rules, its token only on its completing page; (j2) the refusal of an unknown reference; (j3) `unauthenticated` (D4 §4.2, §14.7); (j4) the old reference refused as another session's, alike with an unknown reference (D4 §12.6, §7.2), and the new preview `scope_contained{restore_id}` (D4 §14.6). (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with one call `upms_record_coordination{offer_ref, max_content, task_ref}` within the envelope, and not the second call; following it verbatim, with its `task_ref` and `max_content`, re-delivers the offer from its first page, its continuations (`offer_ref` with `continuation_token`) the rest, and writes no record, with no `declarations_required`; after its last page the second call is accepted; the foreign and unknown references are refused alike, and each pairing is `plan_invalid{reason: argument}` (D4 §10.10, §12.1) | Copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery, a cancelled scheduled deletion's fresh preview included; serve a `preview_ref` whose result record is missing since restore; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; write a record, or accept another session's `offer_ref`, on an offer's re-delivery; refuse the offered call's `task_ref` or `max_content`; require `declarations` of a re-delivery; resolve an old reference before the session refusal after an unproven restore; not count a re-delivered page toward the offer's release; bound `explain_access`'s `task_ref` by characters only |

````

Now:

````text
| Q3-9 RF-1 | D4 §4.2, §7.2, §10.3, §10.5, §10.7, §10.10, §12.1, §12.6, §14.4, §14.6, §14.7, §19, §24 R-37, R-40, R-41 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, each through its continuations to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it: (j1) after a proven restore, by its session kept and resumed with its new secret, the preview surviving; (j2) the same with the preview's result record missing since restore; (j3) after a restore that replaced the credentials, the old session's old secret; (j4) after an unproven restore that replaced the credentials, before its scope's review, from a session S2 opened with the new secret: the old reference, and separately a new `delete_preview` over targets of the contained scope that S2 could read outside containment. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row; then the offered call through its continuations; then the second call with `key_offer_ref` and `key_choice`; and `offer_ref` from another session, unknown, beside `kind`, `key_choice`, `declarations` and `request_id`, each also with a foreign reference; the offered call sent without `declarations`. (m) `max_content: 0` under a task allowance that holds the first page, for `search`, `discover`, coordination-record `expand`, `get_history` and a deletion preview. (n) `get_overview` at `index` and the class's limit whose first line does not fit; its restore coverage unreadable (a failpoint), and over its line bound; a `search` whose one-item page no class holds; a `discover` page over the orientation limit | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page; on every page of both routes, no deletion request, schedule or schedule state, barrier, result record or idempotency entry changes, only release records. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j1) The preview re-delivered under D4 §12.6's rules, its token only on its completing page; (j2) the refusal of an unknown reference; (j3) `unauthenticated` (D4 §4.2, §14.7); (j4) the old reference refused as another session's, alike with an unknown reference (D4 §12.6, §7.2), and the new preview `scope_contained{restore_id}` (D4 §14.6). (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with one call `upms_record_coordination{offer_ref, max_content, task_ref}` within the envelope, and not the second call; following it verbatim, with its `task_ref` and `max_content`, re-delivers the offer from its first page, its continuations (`offer_ref` with `continuation_token`) the rest, and writes no record, with no `declarations_required`; after its last page the second call is accepted; the foreign and unknown references are refused alike, and each pairing is `plan_invalid{reason: argument}` (D4 §10.10, §12.1). (m) Each offers the recovery a too-small positive `max_content` gets, carrying `task_ref`, and following it delivers the page. (n) No call, the envelope stating `recovery_unavailable` with reason `page_over_limits`, or `coverage_unavailable` for both coverage fixtures; no page is released without its coverage | Suppress the call at a zero `max_content`; offer the request itself again at a terminal state; drop restore coverage to fit; omit `recovery_unavailable`; copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery, a cancelled scheduled deletion's fresh preview included; serve a `preview_ref` whose result record is missing since restore; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; write a record, or accept another session's `offer_ref`, on an offer's re-delivery; refuse the offered call's `task_ref` or `max_content`; require `declarations` of a re-delivery; resolve an old reference before the session refusal after an unproven restore; not count a re-delivered page toward the offer's release; bound `explain_access`'s `task_ref` by characters only |

````

### 1.68.6 counts

Was:

````text
covered 718, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 780.
````

Now:

````text
covered 719, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 781.
````

### 1.68.7 C-10.10-21

Was:

````text
| C-10.10-20 | The recovery chooses its call for the one-item page's `G_ref` plus the re-issue margin | Q3-2 | covered | D4 0.55 (R-36); a fixed-size page for 1.58 (F-I11AR6-01) |

````

Now:

````text
| C-10.10-20 | The recovery chooses its call for the one-item page's `G_ref` plus the re-issue margin | Q3-2 | covered | D4 0.55 (R-36); a fixed-size page for 1.58 (F-I11AR6-01) |
| C-10.10-21 | An envelope-only answer offers its recovery whenever one is available, a zero `max_content` included; where none can help it offers no call and states `recovery_unavailable` with reason `page_over_limits` or `coverage_unavailable`, never dropping required coverage or repeating the request | Q3-9 | covered | added for D4 0.66 (R-41) |

````
