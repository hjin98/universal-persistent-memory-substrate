# UPMS D4 Specification, Change Map (Candidate 0.68 → 0.69)

30 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.69 states the owner's decision D-202 (`UPMS_Owner_Ratification_D4_0_68_Evidence_1_70_Increment_11c_2026-11-30.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` | `0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-202 (Owner Questions 23 §3(a); F-11C-R4-01) | §10.10: a later row that no permitted page or smaller layer can hold within the class's limits answers `page_over_limits` before the allowance; the allowance judgment covers the page that starts at a later page's stopping row, with its estimate; R-41 restated |

## Edits

### 0.69.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.68

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.69

````

### 0.69.2 kind: revision 0.69

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.70. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68_Change_History.md`;
````

Now:

````text
Revision 0.68 was ratified with evidence 1.70 (D-200, `UPMS_Owner_Ratification_D4_0_68_Evidence_1_70_Increment_11c_2026-11-30.md`). **Revision 0.69** states the owner's decision D-202 of that record and changes nothing else: on a later page, a row that no permitted page or smaller layer can hold within the class's limits answers `recovery_unavailable{reason: page_over_limits}` before the task allowance is judged, since a restart could only send again the rows the agent holds; and the allowance judgment covers the page that starts at the row a later page stopped at, when the class's limits hold it (§10.10, reading R-41; F-11C-R4-01). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.71. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69_Change_History.md`;
````

### 0.69.3 date

Was:

````text
**Date:** 29 November 2026

````

Now:

````text
**Date:** 30 November 2026

````

### 0.69.4 author: revision 0.69

Was:

````text
revision 0.53 under the owner's delegation of regular decisions (D-147). No subagents
````

Now:

````text
revision 0.53 under the owner's delegation of regular decisions (D-147); revision 0.69 after the owner's answer "Ratify, accept, 3(a)" (30 November 2026), recorded as D-202. No subagents
````

### 0.69.5 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` (the acceptance evidence)
````

### 0.69.6 §10.10 a later row no class can hold; the allowance at a later page

Was:

````text
  - **The task allowance is judged next.** Where the remaining task allowance, positive or not, cannot hold the operation's smallest first page (with the margin of reading R-36 where the operation's recovery uses one), the one call is the owner's escalation of §10.6, `escalate` by `owner_direct_entry`, for every operation as for `search`.
````

Now:

````text
  - **A later row that no class can hold is judged next** (D-202). This and the next bullet's later-page clause apply to every operation other than `search` and `discover`, whose recoveries the bullets above and §10.7 state. On a later page, where no permitted page or smaller layer that starts at the row the page stopped at fits within the class's limits, its coverage counted in it, a restart (reading R-40) could only send again the rows the agent holds. So the answer offers no call and states `recovery_unavailable{reason: page_over_limits}`, whatever the task allowance.
  - **The task allowance is judged next.** Where the remaining task allowance, positive or not, cannot hold the operation's smallest first page (with the margin of reading R-36 where the operation's recovery uses one), or, on a later page, the smallest page that starts at the row the page stopped at, the one call is the owner's escalation of §10.6, `escalate` by `owner_direct_entry`, for every operation as for `search`. Its estimated content size is that later page's where the allowance cannot hold it, and the first page's otherwise.
````

### 0.69.7 R-41 reading

Was:

````text
Unreadable coverage is judged before the allowance, since the page's size is then unknown (SC-D467-01).
````

Now:

````text
Unreadable coverage is judged before the allowance, since the page's size is then unknown (SC-D467-01). On a later page of an operation other than `search` and `discover`, a row that no permitted page or layer can hold within the class's limits is judged next, before the allowance, since a restart could only send again the rows the agent holds (D-202); a row the class's limits hold is judged with the allowance, which then covers the page that starts at it.
````

### 0.69.8 R-41 rationale

Was:

````text
Astra's round five found the positive balance below the smallest page, the structure-only `search` answer and an undefined coverage bound (SC-D466-01, F-D466-01, F-D466-02) |
````

Now:

````text
Astra's round five found the positive balance below the smallest page, the structure-only `search` answer and an undefined coverage bound (SC-D466-01, F-D466-01, F-D466-02). Under 0.68's order, a later row over the class's limits with a short allowance asked the owner's approval, and the retry then answered `page_over_limits` (F-11C-R4-01); the owner chose to judge that row first (D-202) |
````
