# UPMS D4 Specification, Change Map (Candidate 0.67 → 0.68)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.68 repairs Astra's independent round six (`UPMS_D4_0_67_Evidence_1_69_Independent_6_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67.md` | `1b0589a215962364df193fc04610dcf37095a675b617b4574ffbb6c3e82fabea` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D467-01 | §10.10: unreadable coverage is judged first, before the task allowance: `coverage_unavailable` whatever the allowance, the coverage never counted as empty |
| F-D467-02 | R-41 states the direct recovery rule, the structure-only `search` included |
| F-D467-01 | Evidence only (1.70) |
| 11c realization (Sol, migration 24) | §5.2's `release` row names `key_offer_ref?` and `deletion_preview_ref?`, which realize §12.1's page counting and §12.6's session binding |

## Edits

### 0.68.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.67

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.68

````

### 0.68.2 kind: revision 0.68

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.69. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67_Change_History.md`;
````

Now:

````text
**Revision 0.68** repairs Astra's independent round six (`UPMS_D4_0_67_Evidence_1_69_Independent_6_Astra_Review.md`, NO-PASS): restore coverage that cannot be read is judged before the task allowance, since the page's size cannot then be established (§10.10, SC-D467-01); R-41 states the direct recovery rule (F-D467-02); and the release record names the recorded offer or preview it delivers (§5.2), as 11c realizes the counting and binding of §12.1 and §12.6. It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.70. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68_Change_History.md`;
````

### 0.68.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_69.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` (the acceptance evidence)
````

### 0.68.4 §5.2 release names the offer or preview

Was:

````text
| `release` | `release_id` | `principal`, `session_id?`, `operation`, `plan_ref?`, `released_revisions[]`, `released_hub_lines[]`, `committed_at` |
````

Now:

````text
| `release` | `release_id` | `principal`, `session_id?`, `operation`, `plan_ref?`, `key_offer_ref?` and `deletion_preview_ref?` (the recorded key offer or deletion preview it delivers, §12.1, §12.6), `released_revisions[]`, `released_hub_lines[]`, `committed_at` |
````

### 0.68.5 §10.10 unreadable coverage first

Was:

````text
  - **The task allowance is judged first.**
````

Now:

````text
  - **Unreadable coverage is judged first.** Where the restore coverage a page must carry (§14.4 step 4) cannot be read, the page's size cannot be established, so the answer offers no call and states `recovery_unavailable{reason: coverage_unavailable}`, whatever the task allowance; the coverage is never counted as empty.
  - **The task allowance is judged next.**
````

### 0.68.6 R-41 direct rule

Was:

````text
A zero `max_content` is a delivery choice, not a terminal state: where the page could be delivered, the envelope offers the recovery a too-small positive bound would get.
````

Now:

````text
A zero `max_content` is a delivery choice, not a terminal state: where the page could be delivered, the envelope offers the operation's recovery call with `max_content` omitted or at the class's limit, and for `search` the re-issue by `plan_ref` without `max_content`, which serves a structure-only answer too. Unreadable coverage is judged before the allowance, since the page's size is then unknown (SC-D467-01).
````
