# UPMS D4 Specification, Change Map (Candidate 0.62 → 0.63)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.63 repairs Astra's independent review of 0.62 (`UPMS_D4_0_62_Evidence_1_64_Independent_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62.md` | `873b2785c53d9a9e64deebf80cc76270ff703093373d9602deda1514d1be9738` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63.md` | `3d7ab2457d7f6cc8733e4c1a883cff26292c6ff4efb260e0c4268e6d5e8ab0b9` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D462-01 | §10.10 names key offers; one none of whose rows fits offers no recovery call, since its second call commits; R-37 and §25 state the limit and its trigger |
| F-D462-02 | §12.6: `targets` or `request_id` beside `preview_ref` is `plan_invalid{reason: argument}`, judged before the reference |
| F-D462-03 | §12.6: a re-delivery commits no deletion request, schedule, barrier or idempotency entry, and is refused `preview_changed` when the preview no longer holds; the evidence discriminates it (1.65) |
| F-D462-01 | Evidence only (1.65) |

## Edits

### 0.63.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.62

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.63

````

### 0.63.2 kind: revision 0.63

Was:

````text
readings R-37 and R-40). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.64. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62_Change_History.md`;
````

Now:

````text
readings R-37 and R-40). **Revision 0.63** repairs Astra's independent review of 0.62 (`UPMS_D4_0_62_Evidence_1_64_Independent_Astra_Review.md`, NO-PASS): a key offer is named among the other results, and one none of whose rows fits offers no recovery call (SC-D462-01); a `preview_ref` beside `targets` or `request_id` is refused with `plan_invalid{reason: argument}` before the reference is resolved, and a re-delivery commits no deletion and is refused with `preview_changed` when the preview no longer holds (§12.6, F-D462-02, F-D462-03). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.65. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63_Change_History.md`;
````

### 0.63.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65.md` (the acceptance evidence)
````

### 0.63.4 §10.10 the results named, a key offer included

Was:

````text
`get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a deletion preview or fresh preview, and `deletion_status`) offers its next calls under these rules (D-199, reading R-37):

````

Now:

````text
`get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer (§12.1), a deletion preview or fresh preview, and `deletion_status`) offers its next calls under these rules (D-199, reading R-37):

````

### 0.63.5 §10.10 a key offer offers no recovery

Was:

````text
  - A continuation call need not fit, as for `search`: the envelope may drop it, counted in `next_calls_omitted`, and its token stays in the result.

````

Now:

````text
  - A continuation call need not fit, as for `search`: the envelope may drop it, counted in `next_calls_omitted`, and its token stays in the result.
  - **A key offer** none of whose rows fits offers **no recovery call**: the answer is the envelope alone, `budget_limited`, with its counts. The offer's second call commits and needs every page of the offer released (§12.1), so it cannot serve as a recovery, and this slice specifies no re-delivery of a recorded offer; the caller asks for an offer again, which commits nothing, with a larger `max_content` (SC-D462-01, reading R-37). A write's acknowledgement carries no content ("Writes echo nothing", below), so it needs no recovery.

````

### 0.63.6 §12.6 preview_ref arguments and commits

Was:

````text
It takes no `request_id`, commits nothing and records no new preview; `targets` beside it is `plan_invalid`. The re-delivery is checked, paginated and given its confirmation token on its completing page exactly as the preview's own delivery is, and a fresh preview keeps its `preview_changed` status.
````

Now:

````text
It takes no `request_id`: `targets` or `request_id` beside it is refused with `plan_invalid{reason: argument}`, judged before the reference is resolved, so the refusal says nothing about the reference. It commits nothing and records no new preview: no deletion request, schedule, barrier or idempotency entry, only the release record of §13.1. The re-delivery is checked, paginated and given its confirmation token on its completing page exactly as the preview's own delivery is: where the target set, an effect or the authorization differs from the recorded preview, it is refused with `preview_changed`, as a confirmation is, and gives no token. A fresh preview keeps its `preview_changed` status.
````

### 0.63.7 R-37 key offers

Was:

````text
and `get_history` and `get_evidence` copied the request's continuation token into the call | 
````

Now:

````text
and `get_history` and `get_evidence` copied the request's continuation token into the call. A key offer none of whose rows fits offers no recovery call, since its second call commits; a re-delivery of a recorded offer is not specified (SC-D462-01) | 
````

### 0.63.8 R-37 reopen

Was:

````text
| A new field in a recovery envelope; a recovery whose fields grow with the request |
````

Now:

````text
| A new field in a recovery envelope; a recovery whose fields grow with the request; a recovery wanted for a key offer |
````

### 0.63.9 §25 reopen trigger

Was:

````text
a recovery is wanted that keeps its page position, or restarts are observed to exhaust task allowances (R-40);
````

Now:

````text
a recovery is wanted that keeps its page position, or restarts are observed to exhaust task allowances (R-40); a recovery is wanted for a key offer none of whose rows fits (R-37);
````
