# UPMS Evidence Specification, Change Map (Candidate 1.69 → 1.70)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.70 is bound with D4 0.68 and repairs Astra's independent round six (`UPMS_D4_0_67_Evidence_1_69_Independent_6_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_69.md` | `b687d046c92d0e6514bceffbb7c98d0537252b85cc0e60b47a03a8d7fd4118be` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D467-01 | Q3-9 (n): the coverage read fails before its size is known, under ample and short allowances, `coverage_unavailable` in both; a mutant |
| F-D467-01 | Q3-9 (m) allowance holds page plus margins; (n) fixtures allowance-sufficient; (o) `discover`'s margin boundary; (f) zero `max_content` |
| C-10.10-21 | Restated to D4 0.68 |

## Edits

### 1.70.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.69

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.70

````

### 1.70.2 revision 1.70 note

Was:

````text
(n)'s coverage fixtures follow D4 0.67's definition (F-D466-02). C-10.10-21 is restated.

Change maps:
````

Now:

````text
(n)'s coverage fixtures follow D4 0.67's definition (F-D466-02). C-10.10-21 is restated.

**Revision 1.70** is bound with D4 0.68 and repairs Astra's independent round six (`UPMS_D4_0_67_Evidence_1_69_Independent_6_Astra_Review.md`, NO-PASS): Q3-9 (n) fails the coverage read before its size is known, under ample and short allowances (SC-D467-01); (m)'s allowance holds the page plus every recovery margin, (n)'s other fixtures are allowance-sufficient, (o) adds `discover`'s margin boundary, and (f)'s zero means `max_content` (F-D467-01). C-10.10-21 is restated.

Change maps:
````

### 1.70.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_69_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70_Change_History.md`; for 1.55
````

### 1.70.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` ("D4 §n")
````

### 1.70.5 Q3-9

Was:

````text
| Q3-9 RF-1 | D4 §4.2, §7.2, §10.3, §10.5, §10.7, §10.10, §12.1, §12.6, §14.4, §14.6, §14.7, §19, §24 R-37, R-40, R-41 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, each through its continuations to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it: (j1) after a proven restore, by its session kept and resumed with its new secret, the preview surviving; (j2) the same with the preview's result record missing since restore; (j3) after a restore that replaced the credentials, the old session's old secret; (j4) after an unproven restore that replaced the credentials, before its scope's review, from a session S2 opened with the new secret: the old reference, and separately a new `delete_preview` over targets of the contained scope that S2 could read outside containment. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row; then the offered call through its continuations; then the second call with `key_offer_ref` and `key_choice`; and `offer_ref` from another session, unknown, beside `kind`, `key_choice`, `declarations` and `request_id`, each also with a foreign reference; the offered call sent without `declarations`. (m) `max_content: 0` under a task allowance that holds the first page, for `search`, `discover`, coordination-record `expand`, `get_history` and a deletion preview; and a `search` that finds no item, so its answer has structure and no memory text. (n) `get_overview` at `index` and the class's limit whose first line does not fit; its restore coverage unreadable (a failpoint); restore coverage that, with the smallest page, exceeds the class's limit while the page alone would fit; a `search` whose one-item page no class holds; a `discover` page over the orientation limit. (o) A named task whose remaining allowance is positive and below the smallest first page, for `get_history` at `index` and for a deletion preview; and one at zero remaining, for `get_overview` | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page; on every page of both routes, no deletion request, schedule or schedule state, barrier, result record or idempotency entry changes, only release records. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j1) The preview re-delivered under D4 §12.6's rules, its token only on its completing page; (j2) the refusal of an unknown reference; (j3) `unauthenticated` (D4 §4.2, §14.7); (j4) the old reference refused as another session's, alike with an unknown reference (D4 §12.6, §7.2), and the new preview `scope_contained{restore_id}` (D4 §14.6). (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with one call `upms_record_coordination{offer_ref, max_content, task_ref}` within the envelope, and not the second call; following it verbatim, with its `task_ref` and `max_content`, re-delivers the offer from its first page, its continuations (`offer_ref` with `continuation_token`) the rest, and writes no record, with no `declarations_required`; after its last page the second call is accepted; the foreign and unknown references are refused alike, and each pairing is `plan_invalid{reason: argument}` (D4 §10.10, §12.1). (m) Each offers its recovery call with `max_content` omitted or at the class's limit, carrying `task_ref`, and following it delivers the page; the empty `search`'s is the re-issue by `plan_ref` without `max_content`, which delivers its structure and charges its `G_ref` to the task. (n) No call, the envelope stating `recovery_unavailable` with reason `page_over_limits`, `coverage_unavailable` for the unreadable coverage and `page_over_limits` for the coverage that makes the page too large; no page is released without its coverage. (o) In each, the one call is the owner's escalation (`escalate` by `owner_direct_entry`), not a retry and not `recovery_unavailable` | Suppress the call at a zero `max_content`; offer the request itself again at a terminal state; drop restore coverage to fit; omit `recovery_unavailable`; offer a retry, or `recovery_unavailable`, where the task allowance is below the smallest page; offer the empty `search` no call; copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery, a cancelled scheduled deletion's fresh preview included; serve a `preview_ref` whose result record is missing since restore; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; write a record, or accept another session's `offer_ref`, on an offer's re-delivery; refuse the offered call's `task_ref` or `max_content`; require `declarations` of a re-delivery; resolve an old reference before the session refusal after an unproven restore; not count a re-delivered page toward the offer's release; bound `explain_access`'s `task_ref` by characters only |

````

Now:

````text
| Q3-9 RF-1 | D4 §4.2, §7.2, §10.3, §10.5, §10.7, §10.10, §12.1, §12.6, §14.4, §14.6, §14.7, §19, §24 R-37, R-40, R-41 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, each through its continuations to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero `max_content` with ample task allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it: (j1) after a proven restore, by its session kept and resumed with its new secret, the preview surviving; (j2) the same with the preview's result record missing since restore; (j3) after a restore that replaced the credentials, the old session's old secret; (j4) after an unproven restore that replaced the credentials, before its scope's review, from a session S2 opened with the new secret: the old reference, and separately a new `delete_preview` over targets of the contained scope that S2 could read outside containment. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row; then the offered call through its continuations; then the second call with `key_offer_ref` and `key_choice`; and `offer_ref` from another session, unknown, beside `kind`, `key_choice`, `declarations` and `request_id`, each also with a foreign reference; the offered call sent without `declarations`. (m) `max_content: 0` under a task allowance that holds the smallest complete first page plus every recovery margin that operation's recovery uses, within the class's limits, for `search`, `discover`, coordination-record `expand`, `get_history` and a deletion preview; and a `search` that finds no item, so its answer has structure and no memory text. (n) Each under ample task allowance unless stated: `get_overview` at `index` and the class's limit whose first line does not fit; its restore coverage unreadable, by a failpoint that fails the coverage read before its size is known, both under ample allowance and under an allowance below the page without coverage; restore coverage that, with the smallest page, exceeds the class's limit while the page alone would fit; a `search` whose one-item page no class holds; a `discover` page over the orientation limit. (o) A named task whose remaining allowance is positive and below the smallest first page, for `get_history` at `index` and for a deletion preview; one at zero remaining, for `get_overview`; and for `discover`, an allowance at least its one-cell page and below that page plus the margin of reading R-36 | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page; on every page of both routes, no deletion request, schedule or schedule state, barrier, result record or idempotency entry changes, only release records. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j1) The preview re-delivered under D4 §12.6's rules, its token only on its completing page; (j2) the refusal of an unknown reference; (j3) `unauthenticated` (D4 §4.2, §14.7); (j4) the old reference refused as another session's, alike with an unknown reference (D4 §12.6, §7.2), and the new preview `scope_contained{restore_id}` (D4 §14.6). (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with one call `upms_record_coordination{offer_ref, max_content, task_ref}` within the envelope, and not the second call; following it verbatim, with its `task_ref` and `max_content`, re-delivers the offer from its first page, its continuations (`offer_ref` with `continuation_token`) the rest, and writes no record, with no `declarations_required`; after its last page the second call is accepted; the foreign and unknown references are refused alike, and each pairing is `plan_invalid{reason: argument}` (D4 §10.10, §12.1). (m) Each offers its recovery call with `max_content` omitted or at the class's limit, carrying `task_ref`, and following it delivers the page; the empty `search`'s is the re-issue by `plan_ref` without `max_content`, which delivers its structure and charges its `G_ref` to the task. (n) No call, the envelope stating `recovery_unavailable` with reason `page_over_limits`, `coverage_unavailable` for the unreadable coverage under either allowance and `page_over_limits` for the coverage that makes the page too large; no page is released without its coverage. (o) In each, the one call is the owner's escalation (`escalate` by `owner_direct_entry`), not a retry and not `recovery_unavailable` | Suppress the call at a zero `max_content`; offer the request itself again at a terminal state; drop restore coverage to fit; omit `recovery_unavailable`; offer a retry, or `recovery_unavailable`, where the task allowance is below the smallest page; offer the empty `search` no call; judge the allowance before unreadable coverage, or count it as empty; copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery, a cancelled scheduled deletion's fresh preview included; serve a `preview_ref` whose result record is missing since restore; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; write a record, or accept another session's `offer_ref`, on an offer's re-delivery; refuse the offered call's `task_ref` or `max_content`; require `declarations` of a re-delivery; resolve an old reference before the session refusal after an unproven restore; not count a re-delivered page toward the offer's release; bound `explain_access`'s `task_ref` by characters only |

````

### 1.70.6 C-10.10-21

Was:

````text
| C-10.10-21 | An envelope-only answer offers its recovery whenever one is available: where the task allowance, positive or zero, cannot hold the smallest first page, the owner's escalation; at a zero `max_content`, the operation's recovery with `max_content` omitted or at the class's limit, a structure-only `search` included; where none can help it offers no call and states `recovery_unavailable` with reason `page_over_limits` (coverage counted in the page) or `coverage_unavailable` (coverage unreadable), never dropping required coverage or repeating the request | Q3-9 | covered | added for D4 0.66 (R-41); revised for D4 0.67 |

````

Now:

````text
| C-10.10-21 | An envelope-only answer offers its recovery whenever one is available: where restore coverage cannot be read, first, no call and `recovery_unavailable{reason: coverage_unavailable}`, whatever the allowance; where the task allowance, positive or zero, cannot hold the smallest first page, the owner's escalation; at a zero `max_content`, the operation's recovery with `max_content` omitted or at the class's limit, a structure-only `search` included; where none can help it offers no call and states `recovery_unavailable` with reason `page_over_limits` (coverage counted in the page) or `coverage_unavailable` (coverage unreadable), never dropping required coverage or repeating the request | Q3-9 | covered | added for D4 0.66 (R-41); revised for D4 0.67 and 0.68 |

````
