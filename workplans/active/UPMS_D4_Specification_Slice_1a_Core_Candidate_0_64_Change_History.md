# UPMS D4 Specification, Change Map (Candidate 0.63 → 0.64)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.64 repairs Astra's independent round two (`UPMS_D4_0_63_Evidence_1_65_Independent_2_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63.md` | `3d7ab2457d7f6cc8733e4c1a883cff26292c6ff4efb260e0c4268e6d5e8ab0b9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64.md` | `8d12cad68cc15992987c5c8ae76c8ebac87110d3e9f06193d915ca072ebe01fc` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D462-01 | §12.1 adds `record_coordination{offer_ref}`, a re-delivery of the recorded key offer that commits nothing; §10.10 makes it a key offer's recovery, so the envelope carries a way forward (core §10.4.2 item 2); §19, R-37 and §25 follow |
| F-D463-01 | §12.6 states a `preview_ref` after a restore: a kept session's surviving preview re-delivered; a missing preview refused as unknown; a contained scope `scope_contained` |
| F-D463-02 | Evidence only (1.66) |

## Edits

### 0.64.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.63

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.64

````

### 0.64.2 kind: revision 0.64

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.65. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63_Change_History.md`;
````

Now:

````text
**Revision 0.64** repairs Astra's independent round two (`UPMS_D4_0_63_Evidence_1_65_Independent_2_Astra_Review.md`, NO-PASS): a key offer's recovery re-delivers the recorded offer by `offer_ref`, committing nothing, so its envelope carries a way forward as core §10.4.2 item 2 requires (§10.10, §12.1, §19, SC-D462-01); and a `preview_ref` after a restore is served only as its recorded preview and session survive (§12.6, F-D463-01). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.66. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64_Change_History.md`;
````

### 0.64.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66.md` (the acceptance evidence)
````

### 0.64.4 §10.10 key offer recovery by offer_ref

Was:

````text
  - **A key offer** none of whose rows fits offers **no recovery call**: the answer is the envelope alone, `budget_limited`, with its counts. The offer's second call commits and needs every page of the offer released (§12.1), so it cannot serve as a recovery, and this slice specifies no re-delivery of a recorded offer; the caller asks for an offer again, which commits nothing, with a larger `max_content` (SC-D462-01, reading R-37). A write's acknowledgement carries no content ("Writes echo nothing", below), so it needs no recovery.

````

Now:

````text
  - **A key offer**'s recovery names the recorded offer by `offer_ref`: `upms_record_coordination{offer_ref, max_content, task_ref}`, which commits nothing (§12.1). The offer's second call, which commits, is never offered as a recovery (SC-D462-01, reading R-37). A write's acknowledgement carries no content ("Writes echo nothing", below), so it needs no recovery.

````

### 0.64.5 §12.1 offer re-delivery by reference

Was:

````text
accepted only after every page of the offer was released to the caller (core §5.4, T55).
````

Now:

````text
accepted only after every page of the offer was released to the caller (core §5.4, T55). **Re-delivery by reference:** `record_coordination{offer_ref, task_ref?, max_content?}` re-delivers, from its first page, a recorded key offer the caller's session was answered with; `offer_ref` is its `offer_id`. It is bound to the caller's principal and session, and any other reference is refused indistinguishably (§7.2). It takes no `request_id` and no `declarations`, writes no record and commits nothing but the release records of §13.1: any other argument beside `offer_ref` is refused with `plan_invalid{reason: argument}`, judged before the reference is resolved. Its pages are checked and paginated exactly as the offer's own delivery, and each is a release of that offer to the caller, so it counts toward the release of every page the second call needs. It is the recovery of a key offer none of whose rows fits (§10.10).
````

### 0.64.6 §12.6 preview_ref after a restore

Was:

````text
A fresh preview keeps its `preview_changed` status. It is the recovery of every preview
````

Now:

````text
A fresh preview keeps its `preview_changed` status. **After a restore** a reference is served only as its recorded preview and its session survive: after a proven restore, a session kept and resumed with its new secret (§14.7) is re-delivered its surviving preview under the rules above, and a preview whose result record is missing since restore is refused as an unknown reference is; after an unproven restore, a contained scope refuses it with `scope_contained` as it refuses every agent request (§14.6). It is the recovery of every preview
````

### 0.64.7 §19 record_coordination offer_ref

Was:

````text
| `upms_record_coordination`, `upms_close_coordination` | `record_coordination`, `close_coordination` | §12.1; declarations required |
````

Now:

````text
| `upms_record_coordination`, `upms_close_coordination` | `record_coordination`, `close_coordination` | §12.1; declarations required, except for the re-delivery of a key offer by `offer_ref` |
````

### 0.64.8 R-37 key offers

Was:

````text
A key offer none of whose rows fits offers no recovery call, since its second call commits; a re-delivery of a recorded offer is not specified (SC-D462-01) | 
````

Now:

````text
A key offer's recovery re-delivers the recorded offer by `offer_ref`, which commits nothing; its committing second call is never a recovery (SC-D462-01) | 
````

### 0.64.9 R-37 reopen

Was:

````text
; a recovery wanted for a key offer |
````

Now:

````text
 |
````

### 0.64.10 §25 reopen trigger

Was:

````text
 a recovery is wanted for a key offer none of whose rows fits (R-37);
````

Now:

````text

````
