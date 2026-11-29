# UPMS D4 Specification, Change Map (Candidate 0.64 → 0.65)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.65 repairs Astra's independent round three (`UPMS_D4_0_64_Evidence_1_66_Independent_3_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64.md` | `8d12cad68cc15992987c5c8ae76c8ebac87110d3e9f06193d915ca072ebe01fc` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65.md` | `c123d4c4126fd01359e565629a43c1d3c3153a9e0976bf7d832e024976b965e0` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D462-01 | §12.1: `offer_ref` takes exactly `offer_ref`, `task_ref`, `max_content` and `continuation_token`, every other argument refused first; §12.6: `preview_ref` likewise names its arguments, `detail` and `continuation_token` included |
| F-D464-01 | §12.6: after a restore, a replaced credential is `unauthenticated`; after an unproven restore a reference from a new session is another session's and refused alike; authentication and that refusal precede containment, which never resolves a reference |
| F-D464-02 | Evidence only (1.67) |

## Edits

### 0.65.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.64

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.65

````

### 0.65.2 kind: revision 0.65

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.66. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64_Change_History.md`;
````

Now:

````text
**Revision 0.65** repairs Astra's independent round three (`UPMS_D4_0_64_Evidence_1_66_Independent_3_Astra_Review.md`, NO-PASS): each re-delivery by reference names the arguments it takes, its continuation included, and refuses any other before resolving the reference (§12.1, §12.6, SC-D462-01); after an unproven restore a reference is refused as another session's, authentication and the indistinguishable refusal judged before containment (§12.6, F-D464-01). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.67. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65_Change_History.md`;
````

### 0.65.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67.md` (the acceptance evidence)
````

### 0.65.4 §12.1 offer_ref arguments

Was:

````text
`record_coordination{offer_ref, task_ref?, max_content?}` re-delivers, from its first page, a recorded key offer the caller's session was answered with; `offer_ref` is its `offer_id`. It is bound to the caller's principal and session, and any other reference is refused indistinguishably (§7.2). It takes no `request_id` and no `declarations`, writes no record and commits nothing but the release records of §13.1: any other argument beside `offer_ref` is refused with `plan_invalid{reason: argument}`, judged before the reference is resolved.
````

Now:

````text
`record_coordination{offer_ref, task_ref?, max_content?, continuation_token?}` re-delivers, from its first page, a recorded key offer the caller's session was answered with; `offer_ref` is its `offer_id`, and `continuation_token` continues the re-delivery from a page it released. It is bound to the caller's principal and session, and any other reference is refused indistinguishably (§7.2). It writes no record and commits nothing but the release records of §13.1: it takes exactly those four arguments, and any other (`kind`, `key`, `value`, `due`, `supersedes`, `decision`, `key_offer_ref`, `key_choice`, `declarations`, `request_id` or any unknown one) is refused with `plan_invalid{reason: argument}`, judged before the reference is resolved.
````

### 0.65.5 §12.6 preview_ref arguments

Was:

````text
**Re-delivery by reference:** `delete_preview{preview_ref, task_ref?, max_content?}` re-delivers,
````

Now:

````text
**Re-delivery by reference:** `delete_preview{preview_ref, task_ref?, max_content?, detail?, continuation_token?}` re-delivers,
````

### 0.65.6 §12.6 preview_ref refusal set

Was:

````text
It takes no `request_id`: `targets` or `request_id` beside it is refused with `plan_invalid{reason: argument}`, judged before the reference is resolved,
````

Now:

````text
It takes exactly those arguments, `continuation_token` continuing the re-delivery from a page it released: `targets`, `request_id` or any other beside it is refused with `plan_invalid{reason: argument}`, judged before the reference is resolved,
````

### 0.65.7 §12.6 unproven restore

Was:

````text
after an unproven restore, a contained scope refuses it with `scope_contained` as it refuses every agent request (§14.6).
````

Now:

````text
an old credential that the restore replaced gets `unauthenticated` (§4.2, §14.7); after an unproven restore every earlier session is ended (§14.6), so a reference used from a session opened after it is another session's and is refused indistinguishably. Authentication and that refusal are judged before containment, which never resolves a reference: `scope_contained` answers only a request that would otherwise be served, such as a new `delete_preview` over readable targets of the contained scope (§14.6).
````
