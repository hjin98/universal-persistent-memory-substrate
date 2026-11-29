# UPMS D4 Specification, Change Map (Candidate 0.61 → 0.62)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.62 repairs the recovery defects reading R-37 routed, under the owner's decision D-199 (`UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md` | `c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62.md` | `873b2785c53d9a9e64deebf80cc76270ff703093373d9602deda1514d1be9738` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR7-01, F-I11AR7-01 (routed by R-37) | D-199: every agent-facing result's next calls keep `task_ref`; every recovery call fits the envelope, without a continuation token or an argument list that varies in number (§10.3, §10.10); a deletion preview's recovery names the preview by `preview_ref` (§12.6, §19); R-37 states the fit, R-40 the restart; §25's trigger is replaced |
| Claude, in scoping | `get_history` and `get_evidence` copied the request's continuation token into their recovery; covered by the same rule and named in R-37 |

## Edits

### 0.62.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.61

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.62

````

### 0.62.2 kind: revision 0.62

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.63. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61_Change_History.md`;
````

Now:

````text
Revision 0.61 was ratified with evidence 1.63 (D-197, `UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md`). **Revision 0.62** repairs the recovery defects that reading R-37 routed, under the owner's decision D-199 (`UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md`): every next call of every agent-facing result keeps the request's task reference, and every recovery call fits the envelope, carrying no continuation token and no argument list that varies in number; a recovery from a later page starts over, and a deletion preview's names the recorded preview by `preview_ref` (§10.3, §10.10, §12.6, §19, readings R-37 and R-40). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.64. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62_Change_History.md`;
````

### 0.62.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64.md` (the acceptance evidence)
````

### 0.62.4 §10.3 next calls keep the task, every operation

Was:

````text
**Next calls keep the task.** Every next call a `search` answer offers (a continuation, a re-issue or the recovery of §10.10) carries the request's `task_ref` when it has one,
````

Now:

````text
**Next calls keep the task.** Every next call a `search` answer offers (a continuation, a re-issue or the recovery of §10.10), and every next call of every other agent-facing result (§10.10, "Recovery of the other operations"), carries the request's `task_ref` when it has one,
````

### 0.62.5 §10.10 recovery of the other operations

Was:

````text
  - A continuation token cannot serve here, since it does not fit the envelope beside its fixed fields (reading R-32).

````

Now:

````text
  - A continuation token cannot serve here, since it does not fit the envelope beside its fixed fields (reading R-32).
- **Recovery of the other operations.** Every other agent-facing result (`discover`'s as §10.7 states it, `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a deletion preview or fresh preview, and `deletion_status`) offers its next calls under these rules (D-199, reading R-37):
  - Every next call it offers (a continuation, a recovery, a fallback to a smaller layer, a fresh preview's retrieval) carries the request's `task_ref` when it has one.
  - Its **recovery call**, the one call of an envelope-only answer in which nothing fits, or of an envelope too large to send whole, fits the 256-token envelope with a `task_ref` at its bound. It carries only fixed or bounded fields: names, identifiers of fixed length, `detail`, counts and sizes of at most ten digits, and the one reference.
  - So it carries **no continuation token**: a recovery offered on a later page starts at the operation's first page, and the pages before are sent again (reading R-40).
  - And it carries **no argument list that varies in number**: a deletion preview's recovery, a fresh preview's included, names the recorded preview by `preview_ref` (§12.6).
  - Each operation keeps the layer and `max_content` its recovery names, at most the class's limit. The allowance check, escalation and class choice of the `search` recovery are not extended to these operations; a follow-up that still does not fit answers with its own recovery.
  - A continuation call need not fit, as for `search`: the envelope may drop it, counted in `next_calls_omitted`, and its token stays in the result.

````

### 0.62.6 §12.6 preview by reference

Was:

````text
so a confirmation always follows a preview whose every page was released to the requester.
````

Now:

````text
so a confirmation always follows a preview whose every page was released to the requester. **Re-delivery by reference:** `delete_preview{preview_ref, task_ref?, max_content?}` re-delivers, from its first page, a recorded preview the caller's session was answered with: a `delete_preview` result, or the fresh preview of a `delete_confirm` or of a cancelled scheduled deletion. `preview_ref` is that result's identifier, of fixed length. It is bound to the caller's principal and session, as the preview's tokens are, and any other reference is refused indistinguishably (§7.2). It takes no `request_id`, commits nothing and records no new preview; `targets` beside it is `plan_invalid`. The re-delivery is checked, paginated and given its confirmation token on its completing page exactly as the preview's own delivery is, and a fresh preview keeps its `preview_changed` status. It is the recovery of every preview (§10.10, reading R-37).
````

### 0.62.7 §19 delete_preview takes preview_ref

Was:

````text
| `upms_delete_preview`, `upms_delete_confirm`, `upms_cancel_deletion`, `upms_deletion_status` | `delete`, `cancel_deletion`, `deletion_status` | Within the session grant |
````

Now:

````text
| `upms_delete_preview`, `upms_delete_confirm`, `upms_cancel_deletion`, `upms_deletion_status` | `delete`, `cancel_deletion`, `deletion_status` | Within the session grant; `upms_delete_preview` also takes `preview_ref` (§12.6) |
````

### 0.62.8 R-37 the other operations fit

Was:

````text
| R-37 | With its task reference at the bound, the recovery envelopes of `search` (its recovery and its terminal re-issue, compact calls of a plan reference), of `discover` (its recovery, a compact call of a plan reference; D-193) and of coordination-record `expand` fit the 256-token envelope; a `search` continuation, whose token is larger, may be dropped from the envelope and stays in the result (§10.3 step 9; SC-I11AR8-01): their other fields are fixed (keys, class and operation names) or bounded (identifiers of fixed length, counts and sizes of at most ten digits), and they carry one reference each. **Not established for other operations' recovery calls** (SC-I11AR7-01, F-I11AR7-01). `delete_preview`, `delete_confirm`'s fresh preview and `deletion_status` copy their whole arguments into the call, so one over many targets can exceed the envelope whatever the task reference; event `expand`, the overview's fallback and `explain_access` offer calls without the task reference. These are defects of those operations' own realizations, which predate this revision; they are routed to them, and this revision does not close them | SC-I11AR6-01 asked the fit over the whole domain. Astra measured 198 reference tokens for a `search` recovery with a 32-token reference, and found the exceptions in round seven | A bounded, session-bound reference to a recorded request for recoveries whose arguments vary in number; the routed repairs of those operations; a new field in a recovery envelope |

````

Now:

````text
| R-37 | With its task reference at the bound, the recovery envelopes of `search` (its recovery and its terminal re-issue, compact calls of a plan reference), of `discover` (its recovery, a compact call of a plan reference; D-193) and of coordination-record `expand` fit the 256-token envelope; a `search` continuation, whose token is larger, may be dropped from the envelope and stays in the result (§10.3 step 9; SC-I11AR8-01): their other fields are fixed (keys, class and operation names) or bounded (identifiers of fixed length, counts and sizes of at most ten digits), and they carry one reference each. **The other operations' recovery calls fit too** (D-199, revision 0.62): each carries only fixed or bounded fields and the one reference, no continuation token and no argument list that varies in number; a deletion preview's, a fresh preview's included, names the recorded preview by `preview_ref` (§10.10, §12.6). Before revision 0.62 they did not (SC-I11AR7-01, F-I11AR7-01): `delete_preview`, `delete_confirm`'s fresh preview and `deletion_status` copied their whole arguments into the call, so one over many targets could exceed the envelope; event `expand`, the overview's fallback and `explain_access` offered calls without the task reference; and `get_history` and `get_evidence` copied the request's continuation token into the call | SC-I11AR6-01 asked the fit over the whole domain. Astra measured 198 reference tokens for a `search` recovery with a 32-token reference, and found the exceptions in round seven; Claude found the continuation-token copy while scoping the repair | A new field in a recovery envelope; a recovery whose fields grow with the request |

````

### 0.62.9 R-40

Was:

````text
| R-39 | `discover` carries no query text, so it serves no similarity proposal and states similarity as `not_evaluated` with reason `no_query_text`. It computes no hub orientation: its answer names `upms_get_overview`, labeled as the hub orientation of annex R14 item 1, outside its next calls | SC-11B-01: a proposal is defined only against a query vector, and R14 item 1 asks for a sample of proposals and hub orientation in the broad step, and annex test T159 labeled similarity samples. D-196 rules option (a) and reads R14 item 1, and T159 with it, so for this slice; the annex text is unchanged until its next revision states the reading | A query-less sample is wanted (medoids, a random or a most-recent sample of eligible records), which needs its own design under annex R5 and an owner decision |

````

Now:

````text
| R-40 | A recovery call never carries a continuation token, so a recovery offered on a later page starts at the operation's first page: the earlier pages are sent and charged again. A preview's confirmation token is still issued only on the completing page of a delivery whose every page was released (§12.6) | R-32: a continuation token, about 170 reference tokens, does not fit the envelope beside its fixed fields. A recovery is the rare path of an answer in which nothing fits; starting over loses no content and keeps the envelope's only call executable (D-199) | A recovery that must keep its position, which needs a position reference that fits the envelope; restarts observed to exhaust task allowances |
| R-39 | `discover` carries no query text, so it serves no similarity proposal and states similarity as `not_evaluated` with reason `no_query_text`. It computes no hub orientation: its answer names `upms_get_overview`, labeled as the hub orientation of annex R14 item 1, outside its next calls | SC-11B-01: a proposal is defined only against a query vector, and R14 item 1 asks for a sample of proposals and hub orientation in the broad step, and annex test T159 labeled similarity samples. D-196 rules option (a) and reads R14 item 1, and T159 with it, so for this slice; the annex text is unchanged until its next revision states the reading | A query-less sample is wanted (medoids, a random or a most-recent sample of eligible records), which needs its own design under annex R5 and an owner decision |

````

### 0.62.10 §25 reopen trigger

Was:

````text
the routed recovery defects of R-37 are repaired, which needs their calls' fit and task attribution tested;
````

Now:

````text
a recovery is wanted that keeps its page position, or restarts are observed to exhaust task allowances (R-40);
````
