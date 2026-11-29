# UPMS Evidence Specification, Change Map (Candidate 1.64 → 1.65)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.65 is bound with D4 0.63 and repairs Astra's independent review of 1.64 (`UPMS_D4_0_62_Evidence_1_64_Independent_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64.md` | `9583b14a41f5dca16d5c72803aafd15fb4916d191d2b9e4519269e66ab83ea79` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65.md` | `0b58f7e8463245996c10b300190429b9f07f5397f84a1b27b03fc5e9a490412a` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-D462-01 | Q3-9 (k) follows every next-call kind of every other operation verbatim and checks its task and charge; `get_context` and key offers included; C-10.3-22 restated |
| SC-D462-01 | Q3-9 (l): a key offer none of whose rows fits offers no call (D4 0.63 §10.10) |
| F-D462-02 | Q3-9 (e)'s oracle is D4 0.63 §12.6's `plan_invalid{reason: argument}`, judged before the reference |
| F-D462-03 | Q3-9 (a), (b), (d), (i), (j): no deletion state added by a re-delivery, `preview_changed` after a change, the restore answer, and the fresh preview of a cancelled scheduled deletion completed; C-12.6-31 restated |

## Edits

### 1.65.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.64

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.65

````

### 1.65.2 revision 1.65 note

Was:

````text
and C-12.6-31 is added for `preview_ref`.

Change maps:
````

Now:

````text
and C-12.6-31 is added for `preview_ref`.

**Revision 1.65** is bound with D4 0.63 and repairs Astra's independent review of 1.64 (`UPMS_D4_0_62_Evidence_1_64_Independent_Astra_Review.md`, NO-PASS): Q3-9 follows every next-call kind of every other operation verbatim, `get_context` and key offers included (F-D462-01, SC-D462-01); its argument oracle is the one D4 0.63 states (F-D462-02); and it checks that a re-delivery commits no deletion, after a change and across a restore (F-D462-03).

Change maps:
````

### 1.65.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65_Change_History.md`; for 1.55
````

### 1.65.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63.md` ("D4 §n")
````

### 1.65.5 Q3-9

Was:

````text
| Q3-9 RF-1 | D4 §10.3, §10.10, §12.6, §19, §24 R-37, R-40 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a deletion with a fresh preview. (e) `preview_ref` from another session of the same principal, from another principal, unknown, naming a result that holds no preview, beside `targets` and beside `request_id`. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits. (b) The same call, re-delivering the fresh preview with status `preview_changed`. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope, and a fresh-preview retrieval carrying `task_ref`. (e) Each reference refused alike with the indistinguishable refusal, each pairing with `plan_invalid{reason: argument}`, and no result record added by any re-delivery. (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it | Copy the targets into the recovery; keep the continuation token; drop `task_ref` from any of the calls in (d) and (f); accept another session's `preview_ref`; issue a confirmation token on a page that does not complete the re-delivery; record a second preview on re-delivery; bound `explain_access`'s `task_ref` by characters only |

````

Now:

````text
| Q3-9 RF-1 | D4 §10.3, §10.10, §12.1, §12.6, §19, §24 R-37, R-40 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits unless stated. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview; then the offered call. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a cancelled scheduled deletion with a fresh preview; then the fresh preview by its retrieval call and by `preview_ref`, to its completing page. (e) `preview_ref` from another session of the same principal, from another principal, unknown, and naming a result that holds no preview; beside `targets` and beside `request_id`, each also with a foreign reference. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters. (i) A `preview_ref` re-delivery after a target was made unreadable to the caller, and after one gained a new authored descendant. (j) A `preview_ref` recorded before a restore and used after it. (k) The matrix: for each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, each next-call kind it can offer (continuation, recovery, fallback to a smaller layer, fresh-preview retrieval), reached from a request with enough allowance for a first page where needed and followed verbatim, its arguments not repaired by the case. (l) `record_coordination` without `key_offer_ref` over similar open records, with `max_content` below the offer's first row | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits (a schedule, since the deletion is bulk, D4 §12.6). Until that confirmation, no re-delivery adds a deletion request, schedule, barrier, result record or idempotency entry; only release records. (b) The same call, re-delivering the fresh preview with status `preview_changed`, with the same counts of deletion state. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope; the retrieval call carries `task_ref`; both routes deliver the fresh preview with status `preview_changed`, its token only on the completing page. (e) Each reference refused alike with the indistinguishable refusal of D4 §7.2; each pairing, with a foreign reference too, `plan_invalid{reason: argument}` (D4 §12.6). (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it. (i) `preview_changed`, with no confirmation token, in both. (j) The answer a retry of the preview's own request gets after that restore. (k) Every followed call carries the request's `task_ref`, and its release is charged to that task, not to the session's default task. (l) The envelope alone, `budget_limited`, with the offer's counts and no next call (D4 §10.10) | Copy the targets into the recovery; keep the continuation token; drop `task_ref` from any one next-call kind of any one operation in (k), a continuation's included; accept another session's `preview_ref`; resolve the reference before judging its arguments; issue a confirmation token on a page that does not complete the re-delivery; record a second preview, or schedule a deletion, on re-delivery; re-deliver a preview that no longer holds; offer the committing key-offer call as a recovery; bound `explain_access`'s `task_ref` by characters only |

````

### 1.65.6 map §12.1

Was:

````text
| §12.1 coordination | T55, DEC-1, COORD-1 |

````

Now:

````text
| §12.1 coordination | T55, DEC-1, COORD-1, Q3-9 |

````

### 1.65.7 C-10.3-22

Was:

````text
| C-10.3-22 | Every other agent-facing result's next calls carry the request's `task_ref`; its recovery call fits the envelope with the reference at its bound, carries no continuation token and no argument list that varies in number, and starts at the first page: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access`, `get_history`, `get_evidence` | Q3-9 | covered | D4 0.62 (D-199; R-37, R-40); was `partial` under D4 0.57 to 0.61, the defects routed (SC-I11AR7-01, F-I11AR7-01) |

````

Now:

````text
| C-10.3-22 | Every other agent-facing result's next calls, of every kind, carry the request's `task_ref`; its recovery call fits the envelope with the reference at its bound, carries no continuation token and no argument list that varies in number, and starts at the first page: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access`, `get_history`, `get_evidence`, `get_context` and key offers; a key offer none of whose rows fits offers no call | Q3-9 | covered | D4 0.62 (D-199; R-37, R-40); was `partial` under D4 0.57 to 0.61, the defects routed (SC-I11AR7-01, F-I11AR7-01) |

````

### 1.65.8 C-12.6-31

Was:

````text
| C-12.6-31 | `delete_preview{preview_ref}` re-delivers a recorded preview of the caller's session from its first page, commits nothing and records no new preview, and issues the confirmation token only on its completing page; another session's, another principal's, an unknown or a non-preview reference is refused alike, and `targets` beside it is `plan_invalid` | Q3-9 | covered | added for D4 0.62 |

````

Now:

````text
| C-12.6-31 | `delete_preview{preview_ref}` re-delivers a recorded preview of the caller's session from its first page; it adds no deletion request, schedule, barrier, result record or idempotency entry, is refused `preview_changed` when the preview no longer holds, and issues the confirmation token only on its completing page; another session's, another principal's, an unknown or a non-preview reference is refused alike, and `targets` or `request_id` beside it is `plan_invalid{reason: argument}`, judged first | Q3-9 | covered | added for D4 0.62; revised for D4 0.63 |

````
