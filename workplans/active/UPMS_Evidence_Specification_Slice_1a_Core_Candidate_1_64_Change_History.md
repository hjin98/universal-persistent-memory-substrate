# UPMS Evidence Specification, Change Map (Candidate 1.63 → 1.64)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.64 is bound with D4 0.62, which repairs the recovery defects reading R-37 routed (D-199). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` | `f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64.md` | `9583b14a41f5dca16d5c72803aafd15fb4916d191d2b9e4519269e66ab83ea79` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| C-10.3-22 (`partial`) | Case Q3-9 discriminates the repairs; the row is covered and names `get_history` and `get_evidence` too |
| D4 0.62 §12.6 `preview_ref` | New row C-12.6-31, covered by Q3-9; Appendix B's counts recomputed (one row added, one `partial` covered) |

## Edits

### 1.64.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.63

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.64

````

### 1.64.2 revision 1.64 note

Was:

````text
and names `get_overview`, labeled, as hub orientation.

Change maps:
````

Now:

````text
and names `get_overview`, labeled, as hub orientation.

**Revision 1.64** is bound with D4 0.62, which repairs the recovery defects reading R-37 routed (D-199, `UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md`). Revision 1.63 was ratified with D4 0.61 (D-197, `UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md`). Case Q3-9 checks every other operation's next calls: their task reference, the recovery's fit with a reference at its bound, its start at the first page without a continuation token, and a deletion preview's re-delivery by `preview_ref`. C-10.3-22 is covered by it, and C-12.6-31 is added for `preview_ref`.

Change maps:
````

### 1.64.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64_Change_History.md`; for 1.55
````

### 1.64.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62.md` ("D4 §n")
````

### 1.64.5 Q3-9

Was:

````text
| Q3-8 DISCOVER-REISSUE-1 | D4 §10.7, §10.10, §24 R-33, R-36 to R-38 | (a) `upms_discover` with `max_content` below its one-cell page, under a named `task_ref` at its bound, with filters at the filter bound; then the offered call. (b) Re-issues by `plan_ref`: of a `search` plan; of a `discover` plan of another session; an absent and a malformed reference; one beside filters, beside malformed filters, beside filters over the bound and beside a continuation token. (c) With the task allowance between the one-cell page and that plus the re-issue margin; and the recovery itself, with a one-cell page near and over the class's limit while the allowance cannot hold it plus the margin (pages of 1,490 and 1,600 against a limit of 1,500, with 1,500 and 1,550 left), and with room in the allowance. (d) Raw filters with duplicates and JSON-escaped text whose normalized JSON measures exactly 256 and exactly 257 pinned reference tokens, built and measured by the case itself rather than by the implementation under test. (e) A narrowing search whose root's filters merged with its own exceed the bound, with more unexplored cells than are listed. (f) A plan over one month; a record committed in that month before its re-issue; then one of its records embargoed before a second re-issue. (g) A re-issue under a `task_ref` other than the plan's. (h) A plan whose stored filters exceed the bound, as a plan recorded under no bound holds them: re-issued, continued, and refined by a narrowing with more unexplored cells than are listed | (a) The envelope alone, `budget_limited`, with one call `upms_discover{plan_ref, max_content, task_ref}` within the 256-token envelope, `max_content` the one-cell page's size plus the margin; following it returns the cell under a new plan that records `reissue_of`, from the first page, released to the same task. (b) Each is refused alike with `plan_invalid{reason: plan_ref}`, before the filters are judged. (c) The owner's escalation, not a re-issue, in each allowance case; with room, no call over the limit, and a re-issue asking for at most the limit near it. (d) At 256 the request runs and echoes the normalized filters; at 257 it is refused with `plan_invalid{reason: filters}` before any plan is recorded. (e) The unexplored part offers the call on the root's filters and not the one on the merged filters. (f) The first re-issue counts the new record, the second no longer counts the embargoed one. (g) The re-issue's release names the second task and draws its content. (h) The re-issue and the continuation are refused with `plan_invalid{reason: filters}`; the narrowing still reports its unexplored sizes and offers no call | Copy the filters into the recovery; accept a plan of any session or operation; judge the filters before `plan_ref`; drop `reissue_of`; judge the allowance after `max_content`, or against the request clipped to the class's limit; leave the filters unbounded, or skip the request's check; offer the merged-filter or the root's call over the bound; restore the plan's snapshot on a re-issue; charge a re-issue to no task; trust a stored plan's filters |

````

Now:

````text
| Q3-8 DISCOVER-REISSUE-1 | D4 §10.7, §10.10, §24 R-33, R-36 to R-38 | (a) `upms_discover` with `max_content` below its one-cell page, under a named `task_ref` at its bound, with filters at the filter bound; then the offered call. (b) Re-issues by `plan_ref`: of a `search` plan; of a `discover` plan of another session; an absent and a malformed reference; one beside filters, beside malformed filters, beside filters over the bound and beside a continuation token. (c) With the task allowance between the one-cell page and that plus the re-issue margin; and the recovery itself, with a one-cell page near and over the class's limit while the allowance cannot hold it plus the margin (pages of 1,490 and 1,600 against a limit of 1,500, with 1,500 and 1,550 left), and with room in the allowance. (d) Raw filters with duplicates and JSON-escaped text whose normalized JSON measures exactly 256 and exactly 257 pinned reference tokens, built and measured by the case itself rather than by the implementation under test. (e) A narrowing search whose root's filters merged with its own exceed the bound, with more unexplored cells than are listed. (f) A plan over one month; a record committed in that month before its re-issue; then one of its records embargoed before a second re-issue. (g) A re-issue under a `task_ref` other than the plan's. (h) A plan whose stored filters exceed the bound, as a plan recorded under no bound holds them: re-issued, continued, and refined by a narrowing with more unexplored cells than are listed | (a) The envelope alone, `budget_limited`, with one call `upms_discover{plan_ref, max_content, task_ref}` within the 256-token envelope, `max_content` the one-cell page's size plus the margin; following it returns the cell under a new plan that records `reissue_of`, from the first page, released to the same task. (b) Each is refused alike with `plan_invalid{reason: plan_ref}`, before the filters are judged. (c) The owner's escalation, not a re-issue, in each allowance case; with room, no call over the limit, and a re-issue asking for at most the limit near it. (d) At 256 the request runs and echoes the normalized filters; at 257 it is refused with `plan_invalid{reason: filters}` before any plan is recorded. (e) The unexplored part offers the call on the root's filters and not the one on the merged filters. (f) The first re-issue counts the new record, the second no longer counts the embargoed one. (g) The re-issue's release names the second task and draws its content. (h) The re-issue and the continuation are refused with `plan_invalid{reason: filters}`; the narrowing still reports its unexplored sizes and offers no call | Copy the filters into the recovery; accept a plan of any session or operation; judge the filters before `plan_ref`; drop `reissue_of`; judge the allowance after `max_content`, or against the request clipped to the class's limit; leave the filters unbounded, or skip the request's check; offer the merged-filter or the root's call over the bound; restore the plan's snapshot on a re-issue; charge a re-issue to no task; trust a stored plan's filters |
| Q3-9 RF-1 | D4 §10.3, §10.10, §12.6, §19, §24 R-37, R-40 | Every trajectory under a named `task_ref` at its bound, 32 pinned reference tokens as its JSON string with escapes, and with `max_content` so small that nothing fits. (a) `upms_delete_preview` over at least 120 explicit targets; then the offered call, then its continuations to the completing page, then `upms_delete_confirm` with the token. (b) A `delete_confirm` whose target set changed since its preview. (c) A preview page reached by a continuation, the next page's first row not fitting. (d) `upms_deletion_status` from a continuation page with no entry fitting, for a deletion with a fresh preview. (e) `preview_ref` from another session of the same principal, from another principal, unknown, naming a result that holds no preview, beside `targets` and beside `request_id`. (f) Event `expand`'s recovery; `get_overview`'s fallback at a zero allowance and after its scan expires; `explain_access` with an envelope too large to send whole. (g) `get_history` and `get_evidence` from a continuation page with nothing fitting. (h) `explain_access` with a `task_ref` over 32 reference tokens and within 128 characters | (a) The envelope alone, `budget_limited`, with one call `upms_delete_preview{preview_ref, max_content, task_ref}` within the 256-token envelope, measured by the case with the pinned tokenizer, and no `next_calls_omitted`; following it returns the preview's first page, the confirmation token comes only on its completing page, and the confirmation commits. (b) The same call, re-delivering the fresh preview with status `preview_changed`. (c) A recovery with no continuation token, starting at the first page. (d) The recovery `upms_deletion_status{deletion_id, max_content, task_ref}` within the envelope, and a fresh-preview retrieval carrying `task_ref`. (e) Each reference refused alike with the indistinguishable refusal, each pairing with `plan_invalid{reason: argument}`, and no result record added by any re-delivery. (f) Each call carries the request's `task_ref`, and following it draws on that task's allowance. (g) A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page. (h) `plan_invalid{reason: task_ref}`, as `search` refuses it | Copy the targets into the recovery; keep the continuation token; drop `task_ref` from any of the calls in (d) and (f); accept another session's `preview_ref`; issue a confirmation token on a page that does not complete the re-delivery; record a second preview on re-delivery; bound `explain_access`'s `task_ref` by characters only |

````

### 1.64.6 map §10.8

Was:

````text
| §10.8 other reads | T17, HIST-1, GRANT-1, EXP-1, PG-1 |

````

Now:

````text
| §10.8 other reads | T17, HIST-1, GRANT-1, EXP-1, PG-1, Q3-9 |

````

### 1.64.7 map §10.10

Was:

````text
| §10.10 content bounds, envelope and task allowance | T17, CM-1 to CM-8, I-6, RETRY-1, V-49, Q3-1, Q3-2 |

````

Now:

````text
| §10.10 content bounds, envelope and task allowance | T17, CM-1 to CM-8, I-6, RETRY-1, V-49, Q3-1, Q3-2, Q3-9 |

````

### 1.64.8 map §12.6

Was:

````text
| §12.6 deletion | T84, T153, BULK-1, T03(a), D2-status, BK-5 |

````

Now:

````text
| §12.6 deletion | T84, T153, BULK-1, T03(a), D2-status, BK-5, Q3-9 |

````

### 1.64.9 counts

Was:

````text
covered 715, later-slice 3, not-testable 22, owner-blocked 3, partial 4, structural 31, total 778.
````

Now:

````text
covered 717, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 779.
````

### 1.64.10 C-10.3-22 covered

Was:

````text
| C-10.3-22 | Other operations' recovery and continuation calls fit the envelope and keep the task reference: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access` |  | partial | D4 0.57 (R-37): known defects of those operations' realizations, routed to them (SC-I11AR7-01, F-I11AR7-01); no case discriminates their repair yet |

````

Now:

````text
| C-10.3-22 | Every other agent-facing result's next calls carry the request's `task_ref`; its recovery call fits the envelope with the reference at its bound, carries no continuation token and no argument list that varies in number, and starts at the first page: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access`, `get_history`, `get_evidence` | Q3-9 | covered | D4 0.62 (D-199; R-37, R-40); was `partial` under D4 0.57 to 0.61, the defects routed (SC-I11AR7-01, F-I11AR7-01) |

````

### 1.64.11 C-12.6-31

Was:

````text
| C-12.6-30 | Mirror and standby are live surfaces while the online replica is enabled; after a disable they are listed copies leaving by verified purge on resynchronization or by attestation | BK-5 (r1), (r2), PURGE-M | covered | added for D4 0.42; revised for D4 0.43 (F-D442-02) |

````

Now:

````text
| C-12.6-30 | Mirror and standby are live surfaces while the online replica is enabled; after a disable they are listed copies leaving by verified purge on resynchronization or by attestation | BK-5 (r1), (r2), PURGE-M | covered | added for D4 0.42; revised for D4 0.43 (F-D442-02) |
| C-12.6-31 | `delete_preview{preview_ref}` re-delivers a recorded preview of the caller's session from its first page, commits nothing and records no new preview, and issues the confirmation token only on its completing page; another session's, another principal's, an unknown or a non-preview reference is refused alike, and `targets` beside it is `plan_invalid` | Q3-9 | covered | added for D4 0.62 |

````
